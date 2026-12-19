import postgres from "npm:postgres@3.4.7";

const BUCKET = "portfolio-analytics-private-archive";
const BATCH = 10000;
const encoder = new TextEncoder();
const decoder = new TextDecoder();
const hex = (b: Uint8Array) => Array.from(b, n => n.toString(16).padStart(2,"0")).join("");
const unhex = (s: string) => Uint8Array.from(s.match(/../g) || [], x => parseInt(x,16));
async function digest(data: Uint8Array) {
  return hex(new Uint8Array(await crypto.subtle.digest("SHA-256",data)));
}
async function gzip(data: Uint8Array) {
  return new Uint8Array(await new Response(new Blob([data]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer());
}
async function gunzip(data: Uint8Array) {
  return new Uint8Array(await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
}
function equal(a: Uint8Array,b: Uint8Array) {
  if (a.length !== b.length) return false;
  let diff=0; for(let i=0;i<a.length;i++) diff|=a[i]^b[i];
  return diff===0;
}
function json(body: unknown,status=200) {
  return new Response(JSON.stringify(body),{status,headers:{"content-type":"application/json","cache-control":"no-store"}});
}
const url=Deno.env.get("SUPABASE_URL")!;
const role=Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const sql=postgres(Deno.env.get("SUPABASE_DB_URL")!,{max:1,prepare:false,connect_timeout:10,idle_timeout:15,ssl:"require"});
async function storage(path:string,method:string,body?:Uint8Array|object) {
  const headers:Record<string,string>={apikey:role,Authorization:"Bearer "+role};
  let payload:BodyInit|undefined;
  if(body instanceof Uint8Array){headers["content-type"]="application/octet-stream";headers["x-upsert"]="false";payload=body;}
  else if(body){headers["content-type"]="application/json";payload=JSON.stringify(body);}
  return await fetch(url+"/storage/v1/"+path,{method,headers,body:payload});
}
async function ensureBucket(){
  const listing=await storage("bucket","GET");
  if(!listing.ok)throw Error("bucket-list-"+listing.status);
  const buckets=await listing.json();
  if(!Array.isArray(buckets))throw Error("bucket-list-format");
  if(!buckets.some(b=>b.id===BUCKET)){
    const c=await storage("bucket","POST",{id:BUCKET,name:BUCKET,public:false});
    if(!c.ok)throw Error("bucket-create-"+c.status);
  }
  const r=await storage("bucket/"+BUCKET,"GET");
  if(!r.ok)throw Error("bucket-read-"+r.status);
  const b=await r.json();if(b.public!==false)throw Error("bucket-not-private");
}
async function seal(plain:Uint8Array,key:CryptoKey,aad:string){
  const packed=await gzip(plain), iv=crypto.getRandomValues(new Uint8Array(12));
  const ct=new Uint8Array(await crypto.subtle.encrypt({name:"AES-GCM",iv,additionalData:encoder.encode(aad)},key,packed));
  const out=new Uint8Array(1+iv.length+ct.length);out[0]=1;out.set(iv,1);out.set(ct,13);return out;
}
async function unseal(blob:Uint8Array,key:CryptoKey,aad:string){
  if(blob[0]!==1||blob.length<30)throw Error("archive-format");
  const packed=new Uint8Array(await crypto.subtle.decrypt({name:"AES-GCM",iv:blob.slice(1,13),additionalData:encoder.encode(aad)},key,blob.slice(13)));
  return await gunzip(packed);
}
Deno.serve(async(req)=>{
  if(req.method!=="POST")return json({error:"method"},405);
  let input:any;
  try {const body=await req.text();if(body.length>1024)return json({error:"invalid"},400);input=JSON.parse(body);}catch{return json({error:"invalid"},400);}
  if(typeof input.run_id!=="string"||!/^[0-9a-f-]{36}$/i.test(input.run_id)||typeof input.token!=="string"||!/^[0-9a-f]{64}$/.test(input.token))return json({error:"unauthorized"},401);
  let stage="authorization";
  try{
    return await sql.begin(async(tx)=>{
      const auth=await tx.unsafe("select r.run_id::text,r.raw_cutoff::text,r.qa_cutoff::text,r.max_event_id::text,r.expected_count::text,r.source_schema,k.decrypted_secret as key_hex from careersite_internal.analytics_archive_run_v1 r cross join vault.decrypted_secrets t cross join vault.decrypted_secrets k where r.run_id=$1::uuid and r.state='pending' and r.token_expires_at>now() and t.name='portfolio_analytics_archive_invocation_v1' and k.name='portfolio_analytics_archive_aes_v1' and extensions.digest(t.decrypted_secret,'sha256')=extensions.digest($2,'sha256')",[input.run_id,input.token]);
      if(auth.length!==1)return json({error:"unauthorized_or_closed"},401);
      const run=auth[0];
      const lock=await tx.unsafe("select pg_try_advisory_xact_lock(hashtext($1)) as ok",[run.run_id]);
      if(!lock[0].ok)return json({error:"busy"},409);
      const key=await crypto.subtle.importKey("raw",unhex(run.key_hex),{name:"AES-GCM"},false,["encrypt","decrypt"]);
      stage="schema";
      const shape=await tx.unsafe("select (jsonb_agg(jsonb_build_object('name',attname,'type',format_type(atttypid,atttypmod),'position',attnum) order by attnum) = (select source_schema from careersite_internal.analytics_archive_run_v1 where run_id=$1::uuid)) as ok from pg_attribute where attrelid='public.careersite_analytics_events'::regclass and attnum>0 and not attisdropped",[run.run_id]);
      if(!shape[0].ok)throw Error("schema-changed");
      stage="bucket";await ensureBucket();
      const progress=await tx.unsafe("select coalesce(max(last_id),0)::text as cursor,coalesce(sum(event_count),0)::text as done from careersite_internal.analytics_archive_chunk_v1 where run_id=$1::uuid",[run.run_id]);
      stage="read";
      const rows=await tx.unsafe("select e.id::text as id,to_jsonb(e)::text as row_json from public.careersite_analytics_events e where e.id>$1::bigint and e.id<=$2::bigint and (e.occurred_at<$3::timestamptz or (e.occurred_at<$4::timestamptz and e.browser_automation is true and e.attribution_source='internal_qa' and e.attribution_role in ('smoke','renewal_smoke'))) order by e.id limit "+BATCH,[progress[0].cursor,run.max_event_id,run.raw_cutoff,run.qa_cutoff]);
      if(rows.length===0){
        stage="manifest";
        const counts=await tx.unsafe("select count(*)::text n from public.careersite_analytics_events e where e.id<=$1::bigint and (e.occurred_at<$2::timestamptz or (e.occurred_at<$3::timestamptz and e.browser_automation is true and e.attribution_source='internal_qa' and e.attribution_role in ('smoke','renewal_smoke')))",[run.max_event_id,run.raw_cutoff,run.qa_cutoff]);
        if(counts[0].n!==run.expected_count||progress[0].done!==run.expected_count)throw Error("population-changed");
        const chunks=await tx.unsafe("select first_id::text,last_id::text,event_count,object_path,plaintext_sha256,ciphertext_sha256,encrypted_bytes::text,verified_at::text from careersite_internal.analytics_archive_chunk_v1 where run_id=$1::uuid order by first_id",[run.run_id]);
        const manifest=encoder.encode(JSON.stringify({version:1,run_id:run.run_id,raw_cutoff:run.raw_cutoff,qa_cutoff:run.qa_cutoff,max_event_id:run.max_event_id,expected_count:run.expected_count,source_schema:run.source_schema,encoding:"AES-256-GCM envelope v1: version byte, 12-byte IV, ciphertext+tag; gzip JSONL",chunks}));
        const aad=run.run_id+"|manifest", encrypted=await seal(manifest,key,aad), path=run.run_id+"/manifest.v1.enc";
        const put=await storage("object/"+BUCKET+"/"+path,"POST",encrypted);
        if(!put.ok && put.status!==409 && put.status!==400)throw Error("manifest-upload");
        const get=await storage("object/authenticated/"+BUCKET+"/"+path,"GET");
        if(!get.ok||!equal(await unseal(new Uint8Array(await get.arrayBuffer()),key,aad),manifest))throw Error("manifest-readback");
        await tx.unsafe("update careersite_internal.analytics_archive_run_v1 set state='verified',verified_at=now() where run_id=$1::uuid and state='pending'",[run.run_id]);
        return json({state:"verified",archived:Number(progress[0].done),chunks:chunks.length});
      }
      const first=rows[0].id,last=rows[rows.length-1].id;
      const path=run.run_id+"/"+first+"-"+last+".jsonl.gz.aes",aad=run.run_id+"|"+first+"|"+last;
      const plain=encoder.encode(rows.map(r=>r.row_json).join("\n")+"\n"),ph=await digest(plain);
      const encrypted=await seal(plain,key,aad);
      stage="upload";
      const put=await storage("object/"+BUCKET+"/"+path,"POST",encrypted);
      if(!put.ok && put.status!==409 && put.status!==400)throw Error("chunk-upload");
      stage="readback";
      const get=await storage("object/authenticated/"+BUCKET+"/"+path,"GET");
      if(!get.ok)throw Error("chunk-download");
      const stored=new Uint8Array(await get.arrayBuffer()),restored=await unseal(stored,key,aad);
      if(!equal(plain,restored)||await digest(restored)!==ph)throw Error("plaintext-mismatch");
      stage="typed-restore";
      const lines=decoder.decode(restored).trimEnd().split("\n");
      if(lines.length!==rows.length)throw Error("line-count");
      const array="["+lines.join(",")+"]";
      const checks=await tx.unsafe("with restored as (select * from jsonb_populate_recordset(null::public.careersite_analytics_events,$1::text::jsonb)) select count(*)::integer n,count(distinct restored.id)::integer ids,count(*) filter(where live.id is null or to_jsonb(live) is distinct from to_jsonb(restored))::integer mismatches from restored left join public.careersite_analytics_events live on live.id=restored.id",[array]);
      if(Number(checks[0].n)!==rows.length||Number(checks[0].ids)!==rows.length||Number(checks[0].mismatches)!==0)throw Error("typed-restore-mismatch");
      stage="record";
      await tx.unsafe("insert into careersite_internal.analytics_archive_chunk_v1(run_id,first_id,last_id,event_count,object_path,plaintext_sha256,ciphertext_sha256,encrypted_bytes) values($1::uuid,$2::bigint,$3::bigint,$4,$5,$6,$7,$8)",[run.run_id,first,last,rows.length,path,ph,await digest(stored),stored.length]);
      return json({state:"pending",batch:rows.length,archived:Number(progress[0].done)+rows.length,expected:Number(run.expected_count),encrypted_bytes:stored.length,last_id:last,typed_restore_mismatches:0});
    });
  }catch(err){const m=err instanceof Error?err.message:"";return json({error:"archive_failed",stage,detail:/^bucket-(list|create|read)-[0-9]{3}$|^bucket-(not-private|list-format)$|^typed-restore-mismatch$|^line-count$/.test(m)?m:undefined,sqlstate:typeof (err as any)?.code==="string"&&/^[0-9A-Z]{5}$/.test((err as any).code)?(err as any).code:undefined},500);}
});