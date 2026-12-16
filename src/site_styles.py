CSS = """
<style>
:root{--navy:#0b1220;--ink:#11151b;--muted:#5e6670;--paper:#f4f0e8;--soft:#e9e2d6;--white:#fffdf8;--copper:#b86134;--line:rgba(17,21,27,.14)}
html{scroll-behavior:smooth}body{margin:0}[data-testid="stAppViewContainer"]{background:var(--paper)}[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stStatusWidget"],#MainMenu,footer:not(.footer){display:none!important}.block-container{max-width:none!important;padding:0!important}[data-testid="stVerticalBlock"]{gap:0!important}
.site{color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Arial,sans-serif}.site *{box-sizing:border-box}.site a{color:inherit}.container{width:min(1180px,calc(100% - 44px));margin:auto}.section{padding:88px 0}.white{background:var(--white)}.paper{background:var(--paper)}.soft{background:var(--soft)}.navy{background:var(--navy);color:var(--white)}
.eyebrow{margin:0 0 14px;color:var(--copper);font-size:10px;font-weight:900;letter-spacing:.16em;text-transform:uppercase}.navy .eyebrow,.hero .eyebrow,.pagehero .eyebrow{color:#e6aa7d}.head{display:grid;grid-template-columns:minmax(0,1fr) minmax(280px,420px);gap:50px;align-items:end;margin-bottom:42px}.head h2{margin:0;font:500 clamp(36px,5vw,60px)/1.03 Georgia,serif;letter-spacing:-.025em}.head p,.muted{color:var(--muted);line-height:1.72}.navy .head p{color:#b8c2cf}
.nav{position:sticky;top:0;z-index:999;background:rgba(11,18,32,.97);color:#fff;border-bottom:1px solid rgba(255,255,255,.09)}.navin{width:min(1240px,calc(100% - 34px));min-height:68px;margin:auto;display:flex;align-items:center;justify-content:space-between;gap:20px}.brand{display:flex;gap:11px;align-items:center;text-decoration:none!important}.brand img{width:38px;height:38px;border-radius:50%;object-fit:cover;border:1px solid rgba(255,255,255,.35)}.brand strong{display:block;font-size:14px}.brand span{display:block;margin-top:3px;color:#9aa6b7;font-size:9px;letter-spacing:.08em;text-transform:uppercase}.links{display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end}.link{padding:9px 10px;color:#c9d0da!important;text-decoration:none!important;font-size:12px;font-weight:700}.link:hover,.link.on{color:#fff!important;background:rgba(255,255,255,.08)}.contactlink{border:1px solid rgba(255,255,255,.28)}
.hero{background:var(--navy);color:#fff}.heroin{min-height:650px;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(360px,.7fr);gap:55px;align-items:center;padding:70px 0}.hero h1,.pagehero h1{margin:0;font:500 clamp(52px,7vw,86px)/.97 Georgia,serif;letter-spacing:-.04em}.hero h1 span{display:block;margin-top:12px;color:#f0c09d;font-size:.48em;letter-spacing:-.02em}.deck{max-width:790px;margin:26px 0 0;color:#c4ceda;font-size:clamp(18px,1.8vw,22px);line-height:1.6}.context{margin-top:22px;color:#95a2b4;font-size:11px;letter-spacing:.06em;line-height:1.6}.portrait{position:relative}.portrait img{width:100%;height:520px;object-fit:cover;object-position:50% 18%;background:#fff}.note{position:absolute;left:-20px;bottom:24px;width:min(320px,84%);padding:16px 18px;background:rgba(255,253,248,.98);color:var(--ink);border-left:4px solid var(--copper);box-shadow:0 18px 45px rgba(0,0,0,.18)}.note span{display:block;color:var(--copper);font-size:9px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}.note strong{display:block;margin-top:6px;font:500 19px/1.28 Georgia,serif}.company{background:#111b2c;color:#e8edf3}.company .container{min-height:64px;display:flex;gap:20px 32px;align-items:center;flex-wrap:wrap}.company span{color:#7e8b9c;font-size:9px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}.company b{font-size:13px}
.actions{display:flex;gap:11px;flex-wrap:wrap;margin-top:30px}.btn{display:inline-flex;min-height:45px;align-items:center;justify-content:center;padding:0 18px;border:1px solid transparent;text-decoration:none!important;font-size:12px;font-weight:850}.primary{background:var(--copper);color:#fff!important}.ghost{border-color:rgba(255,255,255,.3);color:#fff!important}.dark{border-color:var(--line);color:var(--ink)!important;background:transparent}.text{padding:0;color:#e6aa7d!important}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);border:1px solid var(--line)}.metric{padding:30px 24px;border-right:1px solid var(--line)}.metric:last-child{border:0}.metric strong{display:block;font:500 clamp(38px,4.5vw,60px)/1 Georgia,serif}.metric p{margin:9px 0 0;color:var(--muted);font-size:13px;line-height:1.55}.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.cert-signal-grid{grid-template-columns:repeat(4,1fr)}.card{padding:26px;background:var(--white);border:1px solid var(--line)}.card .n,.card .org{color:var(--copper);font-size:9px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}.card h3{margin:28px 0 11px;font:500 25px/1.15 Georgia,serif}.card p{margin:0 0 12px;color:var(--muted);font-size:14px;line-height:1.68}.presence-card{padding:0;overflow:hidden;display:flex;flex-direction:column;min-height:100%}.presence-media{height:218px;padding:0;background:#e7e2d9;border-bottom:1px solid var(--line);overflow:hidden}.presence-media img{display:block;width:100%;height:100%;object-fit:cover;object-position:center}.presence-media.contain{padding:16px;background:#f0ece4}.presence-media.contain img{object-fit:contain}.presence-media.portrait-cover{height:auto;aspect-ratio:4/5;padding:0;background:#0b1220}.presence-media.portrait-cover img{object-fit:contain}.presence-media.ambassador-focus img{object-position:center 58%}.presence-body{padding:24px 26px 22px;display:flex;flex:1;flex-direction:column}.presence-body h3{margin:18px 0 11px}.presence-body p:last-child{margin-top:auto;padding-top:8px}.presence-body a{text-decoration:none;font-weight:800;font-size:12px}.proof{margin-top:22px;padding-top:17px;border-top:1px solid var(--line);font-size:12px;font-weight:800;line-height:1.55}
.flow{display:grid;grid-template-columns:repeat(6,1fr);border:1px solid rgba(255,255,255,.17)}.step{position:relative;padding:23px 16px;min-height:140px;border-right:1px solid rgba(255,255,255,.13)}.step:last-child{border:0}.step span{color:#e4a97d;font-size:9px;font-weight:900;letter-spacing:.13em}.step strong{display:block;margin-top:24px;font:500 19px/1.25 Georgia,serif}.step:after{content:"→";position:absolute;right:-9px;top:50%;background:var(--navy);padding:3px;color:#c3cbd6}.step:last-child:after{display:none}.flowcopy{max-width:850px;margin:26px 0 0;color:#b9c3cf;line-height:1.7}
.principles{display:grid;grid-template-columns:repeat(2,1fr);gap:1px;background:var(--line);border:1px solid var(--line)}.principle{padding:31px;background:var(--white)}.principle span{color:var(--copper);font-size:9px;font-weight:900;letter-spacing:.14em}.principle h3{margin:16px 0 10px;font:500 26px/1.15 Georgia,serif}.principle p{margin:0;color:var(--muted);font-size:14px;line-height:1.7}.twocol{display:grid;grid-template-columns:minmax(0,.75fr) minmax(0,1.2fr);gap:65px;align-items:start}.twocol h2{margin:0;font:500 clamp(37px,5vw,58px)/1.04 Georgia,serif}.chips{display:flex;gap:8px;flex-wrap:wrap}.chips span{padding:9px 11px;background:var(--white);border:1px solid var(--line);font-size:11px;font-weight:700}.twocol .muted{margin-top:22px}
.thoughts{display:grid;grid-template-columns:repeat(4,1fr);gap:15px}.thought{display:flex;flex-direction:column;min-height:285px;padding:23px;background:#132035;border:1px solid rgba(255,255,255,.12);color:#fff!important;text-decoration:none!important}.thought .topic{color:#e3a576;font-size:9px;font-weight:900;letter-spacing:.13em;text-transform:uppercase}.thought h3{margin:30px 0 12px;font:500 24px/1.12 Georgia,serif}.thought p{margin:0;color:#b9c3cf;font-size:13px;line-height:1.62}.thought .read{margin-top:auto;padding-top:18px;font-size:11px;font-weight:850}.speak{display:grid;grid-template-columns:minmax(320px,.95fr) minmax(0,1fr);gap:55px;align-items:center}.speak img{width:100%;aspect-ratio:16/10;object-fit:cover}.speak h2{margin:0 0 18px;font:500 clamp(36px,5vw,56px)/1.04 Georgia,serif}.speak p{color:var(--muted);line-height:1.72}.prooflist{display:grid;gap:10px;margin-top:23px}.proofitem{padding:13px 15px;background:var(--white);border-left:3px solid var(--copper);font-size:12px;line-height:1.55}
.cta{background:var(--copper);color:#fff}.ctain{padding:70px 0;display:grid;grid-template-columns:1fr auto;gap:45px;align-items:center}.cta h2{margin:0;font:500 clamp(34px,5vw,54px)/1.05 Georgia,serif}.cta p{max-width:780px;margin:15px 0 0;color:#f8dfcf;line-height:1.67}.pagehero{padding:90px 0 78px;background:var(--navy);color:#fff}.pagehero p:last-child{max-width:850px;margin:24px 0 0;color:#bdc7d4;font-size:20px;line-height:1.62}
.case{display:grid;grid-template-columns:225px 1fr;gap:52px;padding:52px 0;border-bottom:1px solid var(--line)}.case:first-child{padding-top:0}.casemeta .org{color:var(--copper);font-size:10px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}.casemeta strong{display:block;margin-top:8px;font:500 19px/1.3 Georgia,serif}.casemeta span{display:block;margin-top:8px;color:var(--muted);font-size:11px}.case h2{margin:0 0 16px;font:500 clamp(30px,4vw,43px)/1.08 Georgia,serif}.case>div>p{color:var(--muted);line-height:1.75}.caseboxes{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.box{padding:18px;background:var(--white);border:1px solid var(--line)}.box span{color:var(--copper);font-size:8px;font-weight:900;letter-spacing:.13em;text-transform:uppercase}.box p{margin:9px 0 0;color:#424950;font-size:12px;line-height:1.6}
.articles{display:grid;grid-template-columns:repeat(2,1fr);gap:17px}.article{display:flex;flex-direction:column;min-height:245px;padding:26px;background:var(--white);border:1px solid var(--line);text-decoration:none!important}.article .topic{color:var(--copper);font-size:9px;font-weight:900;letter-spacing:.13em;text-transform:uppercase}.article h3{margin:26px 0 11px;font:500 29px/1.1 Georgia,serif}.article p{margin:0;color:var(--muted);font-size:13px;line-height:1.66}.article .read{margin-top:auto;padding-top:19px;font-size:11px;font-weight:850}.leadership-identity{display:grid;grid-template-columns:minmax(280px,.56fr) minmax(0,1fr);gap:52px;align-items:center}.identity-copy h2{margin:0;font:500 clamp(38px,5vw,58px)/1.04 Georgia,serif;letter-spacing:-.02em}.identity-copy>p:not(.eyebrow){margin:20px 0 0;color:var(--muted);line-height:1.75}.identity-chips{margin-top:24px}.leadership-visual{margin:0}.leadership-card{position:relative;overflow:hidden;min-height:720px;padding:30px;background:#fbfdff;border:1px solid var(--line);box-shadow:0 18px 45px rgba(11,18,32,.08)}.leadership-card:before{content:"";position:absolute;inset:0;background:linear-gradient(145deg,rgba(16,137,244,.04),transparent 42%);pointer-events:none}.leadership-card-top{position:relative;z-index:2;display:flex;align-items:flex-end;justify-content:space-between;gap:18px;padding-bottom:18px;border-bottom:1px solid #d7e1eb}.leadership-card-top span{color:#0b2c59;font-size:12px;font-weight:900;letter-spacing:.22em}.leadership-card-top small{color:#60728a;font-size:9px;font-weight:800;letter-spacing:.15em}.leadership-card-title{position:relative;z-index:2;max-width:620px;margin-top:24px;color:#0b1220;font:700 clamp(24px,2.8vw,36px)/1.08 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;letter-spacing:-.03em}.venn-stage{position:relative;width:100%;max-width:650px;height:500px;margin:18px auto 0}.venn-circle{position:absolute;display:flex;flex-direction:column;align-items:center;justify-content:center;width:330px;height:330px;padding:48px;text-align:center;border-radius:50%;color:#fff;box-shadow:inset 0 0 0 1px rgba(255,255,255,.2)}.venn-circle strong{font:700 23px/1.12 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}.venn-circle span{max-width:220px;margin-top:16px;color:rgba(255,255,255,.88);font-size:12px;font-weight:650;line-height:1.5}.venn-business{left:0;top:28px;background:rgba(4,65,126,.93)}.venn-ai{right:0;top:28px;background:rgba(16,137,244,.88)}.venn-tech{left:50%;bottom:0;transform:translateX(-50%);background:rgba(7,79,145,.92)}.venn-center{position:absolute;z-index:5;left:50%;top:48%;display:flex;flex-direction:column;align-items:center;justify-content:center;width:175px;height:175px;padding:20px;text-align:center;transform:translate(-50%,-50%);border-radius:50%;background:rgba(225,243,255,.97);border:1px solid rgba(11,44,89,.15);box-shadow:0 12px 32px rgba(11,18,32,.14);color:#0b1f3a}.venn-center strong{font:800 21px/1.08 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}.venn-center span{margin-top:12px;color:#52677f;font-size:9px;font-weight:900;letter-spacing:.08em;text-transform:uppercase}.leadership-card-bottom{position:relative;z-index:2;margin-top:12px;padding-top:18px;border-top:1px solid #d7e1eb;color:#0b2c59;font-size:13px;font-weight:800;letter-spacing:.08em;text-transform:uppercase}.leadership-card-bottom strong{color:#1089f4}
.about{display:grid;grid-template-columns:minmax(300px,.7fr) minmax(0,1fr);gap:65px}.about img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 18%}.about h2{margin:0 0 20px;font:500 clamp(38px,5vw,58px)/1.04 Georgia,serif}.about p{color:var(--muted);line-height:1.78}.timeline{margin-top:30px;border-top:1px solid var(--line)}.trow{display:grid;grid-template-columns:125px 1fr;gap:24px;padding:17px 0;border-bottom:1px solid var(--line)}.trow b{color:var(--copper);font-size:10px}.trow strong{display:block;font-size:13px}.trow span{display:block;margin-top:4px;color:var(--muted);font-size:12px}.lensgrid{display:grid;grid-template-columns:minmax(0,.65fr) minmax(0,1.1fr);gap:60px}.lensaside{position:sticky;top:100px;align-self:start}.lensaside h2{margin:0;font:500 35px/1.08 Georgia,serif}.lenssection{padding-bottom:35px;margin-bottom:35px;border-bottom:1px solid var(--line)}.lenssection h3{margin:0 0 12px;font:500 29px/1.12 Georgia,serif}.lenssection>p{color:var(--muted);line-height:1.7}.bullets{display:grid;gap:9px;margin-top:16px}.bullets div,.focus div{padding:11px 13px;background:var(--white);border:1px solid var(--line);font-size:12px;line-height:1.55}
.contactgrid{display:grid;grid-template-columns:1fr minmax(310px,.6fr);gap:60px}.contactgrid h2{margin:0 0 18px;font:500 clamp(37px,5vw,58px)/1.04 Georgia,serif}.contactgrid p{color:var(--muted);line-height:1.75}.focus{display:grid;gap:9px;margin-top:24px}.contactcard{padding:29px;background:var(--navy);color:#fff}.contactcard span{color:#e5aa7c;font-size:9px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}.contactcard a{display:block;margin-top:16px;color:#fff!important;text-decoration:none;font-weight:750}.contactcard p{margin-top:24px;color:#aeb8c5;font-size:12px}.leadership-cert-highlight{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(240px,.45fr);gap:36px;align-items:start;margin:0 0 24px;padding:38px;background:linear-gradient(180deg,#f8fbff 0%,#eef5ff 100%);border:1px solid #c9dcf7;color:#102a43;box-shadow:0 18px 55px rgba(0,86,210,.08)}.leadership-cert-main{display:flex;flex-direction:column}.leadership-cert-kicker{color:#0056d2;font-size:9px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}.leadership-cert-highlight h3{max-width:820px;margin:14px 0 10px;color:#102a43;font:500 clamp(32px,4vw,50px)/1.02 Georgia,serif}.leadership-cert-issuer{color:#486581;font-size:11px;font-weight:800;letter-spacing:.04em}.leadership-cert-lead{max-width:860px;margin:24px 0 0;color:#334e68;font-size:15px;line-height:1.75}.leadership-cert-highlight .btn.ghost{border-color:#9fc1f0;color:#0056d2!important;background:#fff}.leadership-cert-highlight .btn.ghost:hover{border-color:#0056d2;background:#f2f7ff}.leadership-cert-meta{margin:18px 0 0;color:#6b7f95;font-size:10px;letter-spacing:.04em}.leadership-cert-side{display:flex;min-width:0;flex-direction:column;gap:16px}.leadership-cert-diploma{display:block;width:min(100%,260px);margin:0 auto;padding:8px;background:#fff;border:1px solid #bfd4f3;text-decoration:none;box-shadow:0 12px 28px rgba(16,42,67,.10)}.leadership-cert-diploma img{display:block;width:100%;height:auto;aspect-ratio:1190/1120;object-fit:contain;background:#fff}.leadership-cert-diploma span{display:block;padding:9px 5px 3px;color:#627d98;font-size:9px;line-height:1.4}.leadership-cert-diploma strong{display:block;margin-bottom:3px;color:#102a43;font-size:11px}.leadership-cert-facts{display:grid;grid-template-columns:1fr 1fr;width:100%;border:1px solid #c9dcf7;background:#fff}.leadership-cert-facts div{display:flex;min-height:104px;flex-direction:column;justify-content:center;padding:17px;background:#fff;border-right:1px solid #d8e6f7;border-bottom:1px solid #d8e6f7}.leadership-cert-facts div:nth-child(2n){border-right:0;background:#f5f9ff}.leadership-cert-facts div:nth-last-child(-n+2){border-bottom:0}.leadership-cert-facts strong{color:#173f7a;font:500 17px/1.12 Georgia,serif}.leadership-cert-facts span{margin-top:7px;color:#627d98;font-size:9px;line-height:1.45}.leadership-cert-depth{grid-column:1/-1;display:grid;grid-template-columns:repeat(2,1fr);gap:12px;padding-top:20px;border-top:1px solid #c9dcf7}.leadership-cert-depth section{padding:20px;background:#fff;border:1px solid #d3e2f5;box-shadow:0 6px 18px rgba(0,86,210,.035)}.leadership-cert-section-label{color:#0056d2;font-size:8px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}.leadership-cert-depth h4{margin:9px 0 12px;color:#102a43;font:500 20px/1.16 Georgia,serif}.leadership-cert-depth p,.leadership-cert-depth li{color:#486581;font-size:11px;line-height:1.55}.leadership-cert-depth p{margin:0 0 10px}.leadership-cert-depth ul{margin:0;padding:0;list-style:none}.leadership-cert-depth li{padding:7px 0;border-bottom:1px solid #e3edf9}.leadership-cert-depth li:last-child{border-bottom:0}.leadership-cert-depth strong{color:#173f7a}.leadership-cert-skills{display:flex;gap:7px;flex-wrap:wrap}.leadership-cert-skills span{padding:7px 9px;border:1px solid #b9d0ef;background:#f5f9ff;color:#174ea6;font-size:9px;line-height:1.2}.leadership-cert-relevance{grid-column:1/-1;padding:17px 20px;background:#eaf3ff;border-left:4px solid #0056d2}.leadership-cert-relevance strong{color:#174ea6;font-size:10px;letter-spacing:.08em;text-transform:uppercase}.leadership-cert-relevance p{margin:6px 0 0;max-width:1040px;color:#334e68;font-size:12px;line-height:1.6}.cert-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.cert-card{display:flex;flex-direction:column;padding:28px;background:var(--white);border:1px solid var(--line);min-height:330px}.cert-card-head{display:flex;align-items:center;justify-content:space-between;gap:20px;padding-bottom:18px;border-bottom:1px solid var(--line)}.cert-kicker{color:var(--copper);font-size:9px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}.cert-date{color:var(--muted);font-size:10px;font-weight:750;white-space:nowrap}.cert-card h3{margin:22px 0 8px;font:500 25px/1.14 Georgia,serif}.cert-issuer{margin-bottom:18px;color:var(--ink);font-size:12px;font-weight:850}.cert-card p{margin:0;color:var(--muted);font-size:14px;line-height:1.7}.cert-links{display:flex;gap:16px;flex-wrap:wrap;margin-top:auto;padding-top:24px}.cert-links a{font-size:11px;font-weight:850;text-decoration:none}.cert-verify{color:var(--copper)!important}.cert-details{margin-top:15px;color:#707782;font-size:10px}.cert-details summary{cursor:pointer;font-weight:800;color:var(--ink)}.cert-details span{display:block;margin-top:8px}.cert-path-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}.cert-path{padding:27px;background:var(--white);border:1px solid var(--line)}.cert-path h3{margin:0 0 11px;font:500 27px/1.15 Georgia,serif}.cert-path p{margin:0;color:var(--muted);font-size:13px;line-height:1.65}.cert-path ul,.cert-archive ul{margin:20px 0 0;padding:0;list-style:none;border-top:1px solid var(--line)}.cert-path li,.cert-archive li{padding:10px 0;border-bottom:1px solid var(--line);font-size:11px;line-height:1.5}.cert-archive{padding:24px;border:1px solid rgba(255,255,255,.18);background:#111b2c}.cert-archive summary{cursor:pointer;color:#fff;font:500 25px/1.2 Georgia,serif}.cert-archive ul{border-color:rgba(255,255,255,.14)}.cert-archive li{color:#c2cbd6;border-color:rgba(255,255,255,.11)}.eitca-feature{padding:96px 0}.eitca-banner{position:relative;height:280px;margin:0 0 48px;overflow:hidden;border:1px solid rgba(255,255,255,.16);background:#111b2c}.eitca-banner:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,18,32,0) 52%,rgba(11,18,32,.42) 100%);pointer-events:none}.eitca-banner img{display:block;width:100%;height:100%;object-fit:cover;object-position:center 48%}.eitca-top{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(320px,.7fr);gap:65px;align-items:end}.eitca-top h2{max-width:780px;margin:0;font:500 clamp(46px,6vw,72px)/1.02 Georgia,serif;letter-spacing:-.03em}.eitca-lead{max-width:800px;margin:24px 0 0;color:#c3ccd7;font-size:18px;line-height:1.7}.eitca-lead strong{color:#fff}.eitca-facts{display:grid;grid-template-columns:repeat(3,1fr);border:1px solid rgba(255,255,255,.18)}.eitca-facts div{padding:22px 18px;border-right:1px solid rgba(255,255,255,.14)}.eitca-facts div:last-child{border-right:0}.eitca-facts strong{display:block;color:#fff;font:500 30px/1 Georgia,serif}.eitca-facts span{display:block;margin-top:8px;color:#9fabb9;font-size:10px;line-height:1.45}.eitca-body{display:grid;grid-template-columns:minmax(0,1fr) minmax(360px,.8fr);gap:60px;margin-top:48px;padding-top:42px;border-top:1px solid rgba(255,255,255,.14)}.eitca-body h3{margin:0 0 14px;color:#fff;font:500 28px/1.15 Georgia,serif}.eitca-body p{max-width:760px;margin:0;color:#b9c3cf;line-height:1.75}.eitca-secondary{margin-top:16px!important;color:#c7d0db!important}.eitca-value-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:26px}.eitca-value-grid div{padding:16px;background:#111b2c;border:1px solid rgba(255,255,255,.14)}.eitca-value-grid strong{display:block;color:#fff;font-size:12px}.eitca-value-grid span{display:block;margin-top:7px;color:#aeb8c5;font-size:11px;line-height:1.55}.eitca-meta-row{display:flex;align-items:center;gap:14px;margin-top:20px}.eu-round-emblem{width:42px;height:42px;min-width:42px;filter:drop-shadow(0 5px 14px rgba(0,0,0,.18))}.eitca-meta-label{display:block;color:#d8a06f;font-size:9px;font-weight:850;letter-spacing:.12em;text-transform:uppercase}.eitca-id{margin:4px 0 0!important;color:#8996a6!important;font-size:10px!important;letter-spacing:.04em}.credly-section{background:#f4f7fa;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}.openai-badge-highlight{display:grid;grid-template-columns:1fr;gap:30px;align-items:start;margin:8px 0 50px;padding:0 0 38px;overflow:hidden;background:#0b1220;border:1px solid #17233a;box-shadow:0 24px 70px rgba(5,8,16,.18)}.openai-badge-art{display:block;min-height:0;background:#080d16;border:0;border-bottom:1px solid rgba(255,255,255,.10)}.openai-badge-art a{display:block;width:100%}.openai-badge-art img{display:block;width:100%;height:auto;aspect-ratio:3/1;object-fit:cover}.openai-badge-copy{min-width:0;padding:0 38px}.openai-badge-kicker{display:block;color:#d8a06f;font-size:9px;font-weight:900;letter-spacing:.14em;text-transform:uppercase}.openai-badge-copy h3{margin:12px 0 18px;color:#fff;font:500 clamp(34px,4vw,52px)/1.04 Georgia,serif;letter-spacing:-.025em}.openai-badge-lead{max-width:760px;margin:0;color:#c4ceda;font-size:16px;line-height:1.75}.openai-badge-facts{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:28px}.openai-badge-facts div{padding:15px 14px;border:1px solid rgba(255,255,255,.14);background:#111b2c}.openai-badge-facts strong{display:block;color:#fff;font-size:11px}.openai-badge-facts span{display:block;margin-top:6px;color:#9faaba;font-size:10px;line-height:1.4}.openai-badge-highlight .btn.ghost{border-color:rgba(255,255,255,.24);color:#fff!important}.openai-badge-meta{margin:16px 0 0;color:#8794a5;font-size:10px;line-height:1.5}.credly-subhead{display:flex;align-items:flex-end;justify-content:space-between;gap:28px;margin:0 0 22px;padding-top:4px}.credly-subtitle{display:block;color:var(--ink);font:500 25px/1.15 Georgia,serif}.credly-subhead p{max-width:720px;margin:8px 0 0;color:var(--muted);font-size:12px;line-height:1.6}.credly-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.credly-card{display:flex;flex-direction:column;min-height:430px;padding:24px;background:#fff;border:1px solid var(--line)}.credly-art{display:flex;height:158px;align-items:center;justify-content:center;margin-bottom:20px;text-decoration:none}.credly-art img{display:block;width:142px;height:142px;max-width:100%;object-fit:contain}.credly-signal{color:var(--copper);font-size:9px;font-weight:900;letter-spacing:.13em;text-transform:uppercase}.credly-card h3{margin:11px 0 9px;font:500 21px/1.15 Georgia,serif}.credly-meta{display:flex;justify-content:space-between;gap:10px;margin-bottom:14px;color:var(--muted);font-size:10px;line-height:1.35}.credly-meta strong{color:var(--ink);font-size:10px}.credly-card p{margin:0;color:var(--muted);font-size:12.5px;line-height:1.65}.credly-verify{margin-top:auto;padding-top:20px;color:var(--copper)!important;font-size:11px;font-weight:850;text-decoration:none}.footer{padding:45px 0 33px;background:#080d16;color:#95a1b0}.footertop{display:grid;grid-template-columns:1fr auto;gap:35px}.footer strong{color:#fff;font:500 24px/1.2 Georgia,serif}.footer p{max-width:650px;font-size:12px;line-height:1.6}.footerlinks,.rolelinks{display:flex;gap:15px;flex-wrap:wrap}.footerlinks{justify-content:flex-end}.footer a{color:#c6ced8!important;text-decoration:none;font-size:11px;font-weight:700}.rolelinks{margin-top:24px;padding-top:20px;border-top:1px solid rgba(255,255,255,.09)}.rolelinks span{color:#697586;font-size:9px;font-weight:900;letter-spacing:.13em;text-transform:uppercase}.copy{margin-top:27px;color:#637081;font-size:10px}
@media(max-width:980px){.heroin,.head,.twocol,.speak,.about,.contactgrid,.lensgrid,.eitca-top,.eitca-body,.leadership-identity,.openai-badge-highlight,.leadership-cert-highlight{grid-template-columns:1fr}.leadership-cert-side{display:grid;grid-template-columns:minmax(220px,.78fr) minmax(0,1.22fr);gap:16px;align-items:stretch}.leadership-cert-diploma{width:100%;margin:0}.leadership-cert-facts{height:100%}.leadership-cert-facts div{min-height:0}.leadership-cert-depth{grid-template-columns:1fr 1fr}.leadership-cert-relevance{grid-column:1/-1}.openai-badge-art{min-height:250px}.openai-badge-facts{grid-template-columns:repeat(2,1fr)}.grid3,.thoughts,.cert-signal-grid,.cert-grid,.credly-grid{grid-template-columns:repeat(2,1fr)}.metrics{grid-template-columns:repeat(2,1fr)}.metric:nth-child(2){border-right:0}.flow{grid-template-columns:repeat(3,1fr)}.step:nth-child(3){border-right:0}.step:nth-child(3):after{display:none}.case{grid-template-columns:1fr;gap:20px}.lensaside{position:static}}
@media(max-width:700px){.leadership-cert-highlight{gap:24px;padding:24px}.leadership-cert-side{display:flex;flex-direction:column;gap:16px}.leadership-cert-depth{grid-template-columns:1fr}.leadership-cert-diploma{width:100%;margin:0}.leadership-cert-highlight h3{font-size:31px}.leadership-cert-facts{grid-template-columns:1fr}.leadership-cert-facts div{min-height:auto;border-right:0;border-bottom:1px solid rgba(255,255,255,.13)}.leadership-cert-facts div:nth-last-child(-n+2){border-bottom:1px solid rgba(255,255,255,.13)}.leadership-cert-facts div:last-child{border-bottom:0}.openai-badge-highlight{gap:22px;padding:0 0 24px;margin-bottom:36px}.openai-badge-copy{padding:0 20px}.openai-badge-art img{width:100%;aspect-ratio:3/1;object-fit:cover}.openai-badge-facts{grid-template-columns:1fr}.credly-subhead{align-items:flex-start;flex-direction:column}.leadership-identity{gap:34px}.leadership-card{min-height:auto;padding:16px 14px 18px}.leadership-card-top{align-items:flex-start;flex-direction:column;gap:5px;padding-bottom:12px}.leadership-card-top span{font-size:10px;letter-spacing:.18em}.leadership-card-top small{font-size:8px;letter-spacing:.11em}.leadership-card-title{max-width:100%;margin-top:18px;font-size:24px;line-height:1.1}.venn-stage{width:100%;max-width:360px;height:350px;margin:16px auto 0;overflow:visible}.venn-circle{width:205px;height:205px;padding:28px}.venn-circle strong{font-size:15px;line-height:1.12}.venn-circle span{display:none}.venn-business{left:0;top:12px}.venn-ai{right:0;top:12px}.venn-tech{left:50%;bottom:0}.venn-center{top:46%;width:118px;height:118px;padding:13px}.venn-center strong{font-size:14px;line-height:1.08}.venn-center span{margin-top:8px;font-size:7px;letter-spacing:.06em}.leadership-card-bottom{margin-top:10px;padding-top:14px;font-size:10px;line-height:1.45;letter-spacing:.05em}.cert-grid,.cert-path-grid,.eitca-facts,.eitca-value-grid,.credly-grid{grid-template-columns:1fr}.credly-card{min-height:auto}.credly-art{height:145px}.credly-art img{width:132px;height:132px}.eitca-banner{height:180px;margin-bottom:34px}.eitca-meta-row{align-items:flex-start}.eu-round-emblem{width:38px;height:38px;min-width:38px}.eitca-facts div{border-right:0;border-bottom:1px solid rgba(255,255,255,.14)}.eitca-facts div:last-child{border-bottom:0}.presence-media{height:230px}.container{width:min(100% - 30px,1180px)}.navin{width:min(100% - 22px,1240px);min-height:62px}.brand span{display:none}.link{padding:8px 6px;font-size:11px}.heroin{min-height:auto;padding:50px 0}.portrait img{height:390px}.note{left:10px}.metrics,.grid3,.thoughts,.articles,.principles,.caseboxes,.cert-signal-grid{grid-template-columns:1fr}.metric{border-right:0;border-bottom:1px solid var(--line)}.flow{grid-template-columns:1fr}.step{border-right:0;border-bottom:1px solid rgba(255,255,255,.13);min-height:auto}.step:after{display:none}.section{padding:68px 0}.pagehero{padding:68px 0 60px}.ctain,.footertop{grid-template-columns:1fr}.footerlinks{justify-content:flex-start}.trow{grid-template-columns:1fr;gap:5px}}

/* Home full-bleed hero: preserve the desktop height while using the whole viewport.
   Keep other site sections on their normal editorial container width. */
.site .hero{width:100%;max-width:none;overflow:hidden}
.site .hero>.heroin{width:100%;max-width:none;margin:0;padding:0;min-height:650px;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:0;align-items:stretch}
.site .hero .heroin>div:first-child{display:flex;min-width:0;flex-direction:column;align-items:flex-start;justify-content:center;padding:40px clamp(28px,5.4vw,106px)}
.site .hero .portrait{min-width:0;min-height:650px;height:100%}
.site .hero .portrait img{display:block;width:100%;height:100%;min-height:650px;object-fit:cover;object-position:50% 18%}
.site .hero .note{left:clamp(18px,2.5vw,40px)}
@media(max-width:980px){
  .site .hero>.heroin{grid-template-columns:minmax(0,1.06fr) minmax(0,.94fr)}
  .site .hero .heroin>div:first-child{padding:35px clamp(22px,4vw,46px)}
  .site .hero h1{font-size:clamp(42px,5.6vw,64px)}
  .site .hero .deck{font-size:clamp(16px,1.9vw,19px)}
  .site .hero .actions{gap:8px}
  .site .hero .btn{font-size:11px}
}
@media(max-width:700px){
  .site .hero>.heroin{grid-template-columns:minmax(0,1fr);min-height:0}
  .site .hero .heroin>div:first-child{padding:44px clamp(18px,5vw,30px) 35px}
  .site .hero h1{font-size:clamp(43px,10vw,60px)}
  .site .hero .deck{margin-top:20px;font-size:16px;line-height:1.55}
  .site .hero .context{margin-top:15px}
  .site .hero .actions{margin-top:22px}
  .site .hero .portrait{height:clamp(280px,78vw,400px);min-height:0}
  .site .hero .portrait img{height:100%;min-height:0;object-position:center 25%}
  .site .hero .note{left:clamp(14px,4vw,24px);bottom:16px;width:min(320px,calc(100% - 28px));padding:12px 14px}
  .site .hero .note strong{font-size:clamp(15px,3.8vw,18px)}
}

/* Production leadership identity graphic: labels are separate from the overlapping circles
   so text cannot be clipped by the Venn geometry on narrow screens. */
.leadership-graphic2{margin:0}
.leadership-graphic2 .lv-card{padding:30px 28px 24px;background:#fbfdff;border:1px solid var(--line);box-shadow:0 18px 45px rgba(11,18,32,.08);overflow:hidden}
.leadership-graphic2 .lv-title{max-width:760px;margin:0 auto 16px;text-align:center;color:#071d43;font:750 clamp(30px,3.6vw,48px)/1.03 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;letter-spacing:-.035em}
.leadership-graphic2 .lv-stage{position:relative;width:min(100%,720px);aspect-ratio:1/1.02;margin:0 auto}
.leadership-graphic2 .lv-circle{position:absolute;width:61%;aspect-ratio:1;border-radius:50%;box-shadow:inset 0 0 0 1px rgba(255,255,255,.25)}
.leadership-graphic2 .lv-business{left:2%;top:8%;background:rgba(7,67,128,.95)}
.leadership-graphic2 .lv-ai{right:2%;top:8%;background:rgba(20,145,241,.90)}
.leadership-graphic2 .lv-tech{left:19.5%;top:40%;background:rgba(5,81,149,.92)}
.leadership-graphic2 .lv-label{position:absolute;z-index:4;text-align:center;color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.14)}
.leadership-graphic2 .lv-label strong{display:block;font:750 clamp(15px,2.1vw,28px)/1.08 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}
.leadership-graphic2 .lv-label small{display:block;margin-top:12px;font-size:clamp(9px,1.15vw,15px);font-weight:550;line-height:1.45;color:rgba(255,255,255,.92)}
.leadership-graphic2 .lv-icon{display:flex;width:42px;height:42px;margin:0 auto 12px;align-items:center;justify-content:center;border:2px solid rgba(255,255,255,.92);border-radius:12px;font-size:16px;font-weight:850;line-height:1;color:#fff}
.leadership-graphic2 .lv-label-business{left:6%;top:23%;width:29%}
.leadership-graphic2 .lv-label-ai{right:6%;top:23%;width:29%}
.leadership-graphic2 .lv-label-tech{left:30%;top:68%;width:40%}
.leadership-graphic2 .lv-center{position:absolute;z-index:7;left:50%;top:46%;display:flex;width:29%;aspect-ratio:1;transform:translate(-50%,-50%);align-items:center;justify-content:center;flex-direction:column;padding:18px;text-align:center;border-radius:50%;background:rgba(226,244,255,.97);border:1px solid rgba(11,44,89,.16);box-shadow:0 12px 30px rgba(11,18,32,.16);color:#071d43}
.leadership-graphic2 .lv-center strong{font:800 clamp(14px,2vw,26px)/1.04 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}
.leadership-graphic2 .lv-center small{display:block;margin-top:12px;color:#3f5876;font-size:clamp(7px,.9vw,11px);font-weight:900;letter-spacing:.11em;text-transform:uppercase;line-height:1.35}
.leadership-graphic2 .lv-tagline{margin-top:14px;padding-top:18px;border-top:1px solid #d6e2ec;text-align:center;color:#071d43;font-size:clamp(10px,1.2vw,14px);font-weight:900;letter-spacing:.12em}
.leadership-graphic2 .lv-tagline b{color:#1689f4}
@media(max-width:700px){
  .leadership-graphic2 .lv-card{padding:18px 12px 16px}
  .leadership-graphic2 .lv-title{margin-bottom:8px;font-size:clamp(24px,7.2vw,31px);line-height:1.04}
  .leadership-graphic2 .lv-stage{width:100%;max-width:390px;aspect-ratio:1/1.04}
  .leadership-graphic2 .lv-circle{width:61%}
  .leadership-graphic2 .lv-business{left:1%;top:8%}
  .leadership-graphic2 .lv-ai{right:1%;top:8%}
  .leadership-graphic2 .lv-tech{left:19.5%;top:40%}
  .leadership-graphic2 .lv-label strong{font-size:clamp(12px,3.8vw,16px);line-height:1.08}
  .leadership-graphic2 .lv-label small{margin-top:7px;font-size:clamp(7px,2.25vw,9px);line-height:1.35}
  .leadership-graphic2 .lv-icon{width:28px;height:28px;margin-bottom:7px;border-radius:8px;border-width:1.5px;font-size:11px}
  .leadership-graphic2 .lv-label-business{left:5%;top:22%;width:30%}
  .leadership-graphic2 .lv-label-ai{right:5%;top:22%;width:30%}
  .leadership-graphic2 .lv-label-tech{left:28%;top:67%;width:44%}
  .leadership-graphic2 .lv-center{top:46%;width:31%;padding:10px}
  .leadership-graphic2 .lv-center strong{font-size:clamp(12px,3.6vw,15px);line-height:1.03}
  .leadership-graphic2 .lv-center small{margin-top:7px;font-size:clamp(6px,1.8vw,8px);letter-spacing:.07em}
  .leadership-graphic2 .lv-tagline{margin-top:8px;padding-top:14px;font-size:clamp(9px,2.7vw,11px);line-height:1.45;letter-spacing:.08em}
}


/* Home: balance three evidence cards with authentic high-resolution photography. */
.site .home-focus-grid,.site .home-case-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;align-items:stretch}
.site .home-photo{position:relative;margin:0;min-height:330px;overflow:hidden;background:#e9e2d6;border:1px solid var(--line)}
.site .home-photo img{display:block;position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 42%}
.site .home-photo--workshop img{object-position:85% center}
.site .home-photo figcaption{position:absolute;left:0;right:0;bottom:0;padding:36px 20px 17px;background:linear-gradient(0deg,rgba(11,18,32,.82),rgba(11,18,32,0));color:#fff;font-size:11px;font-weight:750;line-height:1.45;letter-spacing:.025em;text-shadow:0 1px 2px rgba(0,0,0,.18)}
@media(max-width:700px){.site .home-focus-grid,.site .home-case-grid{grid-template-columns:minmax(0,1fr)}.site .home-photo{height:330px;min-height:0}}

/* Portfolio journey: explicit, accessible paths instead of a generic link directory. */
.site .journey-section{padding:56px 0 68px}
.site .journey-intro{max-width:900px;margin-bottom:28px}
.site .journey-intro h2{font:500 clamp(31px,4vw,45px)/1.12 Georgia,serif;letter-spacing:-.025em;margin:0}
.site .journey-intro p:last-child{max-width:820px;color:var(--muted);line-height:1.65;margin:16px 0 0}
/* The first Home introduction spans the full site container, not a narrow column.
   Put the identity statement and its context side-by-side on large screens. */
.site .journey-section .journey-intro{width:100%;max-width:none;display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.15fr);column-gap:clamp(32px,5vw,78px);align-items:end;margin-bottom:34px}
.site .journey-section .journey-intro>.eyebrow{grid-column:1;grid-row:1}
.site .journey-section .journey-intro>h2{grid-column:1;grid-row:2;max-width:none}
.site .journey-section .journey-intro>p:last-child{grid-column:2;grid-row:1 / span 2;max-width:none;margin:0;font-size:clamp(15px,1.3vw,17px);line-height:1.66}
@media(max-width:800px){.site .journey-section .journey-intro{display:block;margin-bottom:26px}.site .journey-section .journey-intro>p:last-child{margin-top:16px;font-size:15px}}
.site .journey-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.site a.journey-card{display:flex;flex-direction:column;min-width:0;min-height:250px;padding:28px 25px;background:var(--white);border:1px solid var(--line);text-decoration:none!important;transition:border-color .18s,box-shadow .18s,transform .18s}
.site a.journey-card:hover,.site a.journey-card:focus-visible{border-color:var(--copper);box-shadow:0 14px 35px rgba(11,18,32,.09);transform:translateY(-2px)}
.site a.journey-card:focus-visible{outline:3px solid var(--copper);outline-offset:3px}
.site .journey-step{font-size:10px;font-weight:850;letter-spacing:.11em;text-transform:uppercase;color:var(--copper)}
.site .journey-card h3{font:500 29px/1.15 Georgia,serif;letter-spacing:-.015em;margin:24px 0 10px}
.site .journey-card p{font-size:13px;line-height:1.7;color:var(--muted);margin:0 0 20px}
.site .journey-link{margin-top:auto;color:var(--ink);font-size:12px;font-weight:850}
.site .journey-next{padding:56px 0}
.site .journey-next .journey-intro{margin-bottom:21px}
.site .journey-next .journey-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
.site .journey-next a.journey-card{min-height:180px}
.site .journey-next .journey-card h3{margin-top:18px}
@media(max-width:800px){.site .journey-grid{grid-template-columns:minmax(0,1fr)}.site .journey-section{padding:40px 0 48px}.site a.journey-card{min-height:0;padding:23px}.site .journey-next{padding:44px 0}}
@media(prefers-reduced-motion:reduce){.site a.journey-card{transition:none}.site a.journey-card:hover{transform:none}}

/* Four homepage entry cards: a balanced 4/2/1 responsive grid.
   Scoped to the homepage journey to preserve two-card secondary journeys. */
.site .journey-section .journey-grid{
  grid-template-columns:repeat(4,minmax(0,1fr));
  gap:16px;
  align-items:stretch;
}
.site .journey-section a.journey-card{
  min-height:334px;
  padding:28px clamp(20px,1.9vw,27px) 27px;
  display:flex;
  flex-direction:column;
  height:100%;
}
.site .journey-section .journey-step{
  display:block;
  min-height:2.9em; /* labels can occupy up to two lines */
  line-height:1.45;
}
.site .journey-section .journey-card h3{
  margin:18px 0 12px;
  min-height:3.48em; /* consistent body-text baseline for 1–3 line headings */
  font-size:clamp(23px,2.1vw,28px);
  line-height:1.16;
}
.site .journey-section .journey-card p{
  flex:1 1 auto;
  margin:0;
  line-height:1.7;
}
.site .journey-section .journey-link{
  display:block;
  flex:0 0 auto;
  margin-top:26px;
  line-height:1.4;
  white-space:normal;
}
@media(max-width:1150px){
  .site .journey-section .journey-grid{
    grid-template-columns:repeat(2,minmax(0,1fr));
    gap:16px;
  }
  .site .journey-section a.journey-card{min-height:285px}
  .site .journey-section .journey-card h3{min-height:2.32em}
}
@media(max-width:650px){
  .site .journey-section .journey-grid{
    grid-template-columns:minmax(0,1fr);
    gap:15px;
  }
  .site .journey-section a.journey-card{
    min-height:0;
    padding:25px;
  }
  .site .journey-section .journey-step{min-height:0}
  .site .journey-section .journey-card h3{
    min-height:0;
    margin:14px 0 11px;
  }
  .site .journey-section .journey-link{margin-top:20px}
}


/* Quiet secondary-page editorial continuation: no remote artwork or oversized cards.
   The micro-cover is native CSS, so even a failed CMS image cannot change layout. */
.site .writing-footer{padding:0;background:var(--paper);color:var(--ink)}
.site .writing-footer-inner{display:grid;grid-template-columns:58px minmax(0,1fr) auto;gap:20px;align-items:center;width:min(1050px,calc(100% - 44px));max-width:1050px;min-width:0;margin:auto;padding:20px 0 23px;border-top:1px solid rgba(31,48,62,.15)}
.site a.writing-footer-art{position:relative;isolation:isolate;display:flex;flex-direction:column;justify-content:space-between;align-items:flex-start;width:58px;height:72px;min-width:58px;min-height:72px;max-width:58px;max-height:72px;margin:0;padding:10px 10px 9px;overflow:hidden;flex-shrink:0;border:1px solid rgba(238,198,166,.22);border-radius:5px;background:linear-gradient(145deg,#263d4b 0%,#132637 72%,#10202d 100%);color:#f6e2d1!important;text-decoration:none!important;box-shadow:0 5px 13px rgba(22,37,48,.10)}
.site .writing-footer-art:after{content:"";position:absolute;top:7px;right:-36px;width:66px;height:66px;border:1px solid rgba(229,178,137,.27);border-radius:50%;pointer-events:none}
.site .writing-footer-art-rule{display:block;position:relative;z-index:1;width:17px;height:2px;background:#d8aa84}
.site .writing-footer-art-mark{display:block;position:relative;z-index:1;font:500 27px/.85 Georgia,serif;letter-spacing:-.065em}
.site .writing-footer-art-label{display:block;position:relative;z-index:1;color:#dfb695;font:800 6.6px/1.15 Arial,sans-serif;letter-spacing:.14em}
.site .writing-footer-copy{min-width:0}
.site .writing-footer-overline{display:flex;align-items:center;flex-wrap:wrap;gap:7px;color:#925f41;font:800 9px/1.4 Arial,sans-serif;letter-spacing:.09em;text-transform:uppercase}
.site .writing-footer-separator{color:#a89d91}
.site .writing-footer-copy h2{margin:5px 0 5px;max-width:760px;color:#243443;font:500 clamp(18px,2vw,22px)/1.19 Georgia,serif;letter-spacing:-.014em;overflow-wrap:anywhere}
.site .writing-footer-copy h2 a{color:inherit!important;text-decoration:none!important}
.site .writing-footer-copy h2 a:hover{color:#9d613b!important}
.site .writing-footer-deck{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:1;overflow:hidden;max-width:68ch;margin:0 0 4px;color:#66707b;font:400 12px/1.5 Arial,sans-serif}
.site .writing-footer-meta{color:#78828b;font:500 10px/1.4 Arial,sans-serif}
.site .writing-footer-action{display:flex;flex-direction:column;align-items:flex-end;justify-content:center;gap:13px;padding-left:20px;border-left:1px solid rgba(31,48,62,.13)}
.site a.writing-footer-open{display:inline-flex;align-items:center;gap:9px;white-space:nowrap;color:#945b3b!important;text-decoration:none!important;font:800 12px/1.4 Arial,sans-serif}
.site .writing-footer-open span{font-size:17px;line-height:1;transition:transform .2s ease}
.site .writing-footer-open:hover span{transform:translate(2px,-2px)}
.site .writing-footer-action nav{display:flex;align-items:center;gap:15px}
.site .writing-footer-action nav a{color:#737d86!important;text-decoration:none!important;font:700 10px/1.4 Arial,sans-serif}
.site .writing-footer-action nav a:hover{color:#945b3b!important}
.site .writing-footer a:focus-visible{outline:2px solid #b87751;outline-offset:4px;border-radius:2px}
@media(max-width:820px){
  .site .writing-footer-inner{grid-template-columns:54px minmax(0,1fr);column-gap:16px;row-gap:7px;padding:18px 0 20px}
  .site a.writing-footer-art{width:54px;min-width:54px;max-width:54px;height:68px;min-height:68px;max-height:68px;grid-row:1/3}
  .site .writing-footer-action{grid-column:2;flex-direction:row;justify-content:flex-start;align-items:center;flex-wrap:wrap;gap:8px 21px;padding:0;border:0}
  .site .writing-footer-action nav{gap:14px}
}
@media(max-width:560px){
  .site .writing-footer-inner{grid-template-columns:46px minmax(0,1fr);column-gap:13px;row-gap:7px;padding:16px 0 18px}
  .site a.writing-footer-art{width:46px;min-width:46px;max-width:46px;height:61px;min-height:61px;max-height:61px;padding:9px 7px 8px;grid-row:1/3}
  .site .writing-footer-art-mark{font-size:23px}
  .site .writing-footer-art-label{font-size:6px}
  .site .writing-footer-overline{font-size:8px;gap:5px}
  .site .writing-footer-copy h2{font-size:17px;line-height:1.2;margin:4px 0 3px}
  .site .writing-footer-deck{display:none}
  .site .writing-footer-meta{font-size:9px}
  .site a.writing-footer-open{font-size:11px}
  .site .writing-footer-action nav a{font-size:9px}
}
@media(prefers-reduced-motion:reduce){.site .writing-footer-open span{transition:none}}
/* Home editorial feature: one rotating Thinking article or Executive AI Briefing,
   contained in a premium two-column story through tablet sizes. */
.site .home-featured{padding:54px 0 64px;background:var(--paper)}
.site .home-featured>.container{width:min(980px,calc(100% - 44px));max-width:100%}
.site .home-featured-topline{display:flex;justify-content:space-between;align-items:baseline;gap:24px;margin:0 0 19px}
.site .home-featured-topline .eyebrow{margin:0}
.site .home-featured-topline>p:last-child{margin:0;color:var(--muted);font-size:12px;line-height:1.5}
.site .home-featured-story{display:grid;grid-template-columns:minmax(0,.43fr) minmax(0,.57fr);align-items:stretch;width:100%;max-width:100%;min-width:0;overflow:hidden;background:var(--navy);color:#fff;box-shadow:0 16px 38px rgba(11,18,32,.11)}
.site a.home-featured-media{position:relative;display:flex;align-items:center;justify-content:center;align-self:stretch;width:100%;min-width:0;min-height:0;overflow:hidden;background:#152337;text-decoration:none!important;isolation:isolate}
.site .home-featured-media:before{content:"";position:absolute;inset:0;background:linear-gradient(120deg,rgba(64,89,106,.21),transparent 68%);pointer-events:none}
.site .home-featured-media img{position:absolute;inset:0;margin:auto;display:block;width:calc(100% - 28px);height:calc(100% - 34px);max-width:calc(100% - 28px);max-height:320px;min-width:0;min-height:0;object-fit:contain;object-position:center}
.site .home-featured-art-fallback{padding:30px 20px;color:#d4e0ec;font:500 25px/1.25 Georgia,serif;letter-spacing:.02em;text-align:center}
.site .home-featured-copy{display:flex;flex-direction:column;justify-content:center;min-width:0;padding:clamp(24px,3.3vw,43px)}
.site .home-featured-kind{margin:0 0 14px;color:#e6aa7d;font-size:10px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;line-height:1.5}
.site .home-featured-copy h2{margin:0;font:500 clamp(27px,2.8vw,38px)/1.14 Georgia,serif;letter-spacing:-.025em;overflow-wrap:anywhere;text-wrap:balance}
.site .home-featured-copy h2 a{text-decoration:none!important;color:#fff!important}
.site .home-featured-copy h2 a:hover{text-decoration:underline!important;text-decoration-thickness:1px!important;text-underline-offset:5px}
.site .home-featured-deck{margin:17px 0 0;max-width:49ch;font-size:clamp(13px,1.3vw,15px);line-height:1.65;color:#cbd5df}
.site .home-featured-date{margin:17px 0 0;color:#a3b2c1;font-size:11px;letter-spacing:.035em}
.site a.home-featured-read{display:inline-flex;align-items:center;align-self:flex-start;gap:16px;min-height:42px;margin-top:17px;padding:9px 0 7px;color:#f3bc96!important;text-decoration:none!important;font-size:13px;font-weight:750;border-bottom:1px solid rgba(243,188,150,.68);transition:border-color .2s,color .2s}
.site a.home-featured-read:hover{color:#fff!important;border-color:#fff}
.site a.home-featured-media:focus-visible,.site .home-featured-copy a:focus-visible{outline:3px solid #f3bc96;outline-offset:4px}
.site .home-featured-paths{display:flex;align-items:center;justify-content:flex-end;flex-wrap:wrap;gap:10px 23px;padding:17px 0 0}
.site .home-featured-paths>span{margin-right:auto;color:var(--muted);font:700 10px/1.5 Arial,sans-serif;letter-spacing:.09em;text-transform:uppercase}
.site .home-featured-paths a{color:var(--ink)!important;text-decoration:none!important;font:750 12px/1.5 Arial,sans-serif;border-bottom:1px solid rgba(154,96,58,.5);padding-bottom:4px}
.site .home-featured-paths a:hover{color:var(--copper)!important;border-bottom-color:var(--copper)}
.site .home-featured-paths a:focus-visible{outline:3px solid var(--copper);outline-offset:4px}
/* The iPad portrait viewport still has room for two balanced columns. */
@media(min-width:701px) and (max-width:980px){
  .site .home-featured-copy{padding:clamp(23px,3vw,34px)}
  .site .home-featured-copy h2{font-size:clamp(27px,3.6vw,33px)}
  .site .home-featured-deck{font-size:13px;line-height:1.58}
  .site .home-featured-media img{width:calc(100% - 22px);max-width:calc(100% - 22px);max-height:270px}
}
@media(max-width:700px){
  .site .home-featured{padding:42px 0 52px}
  .site .home-featured-story{grid-template-columns:minmax(0,1fr)}
  .site a.home-featured-media{height:clamp(155px,33vw,220px);min-height:0;max-height:220px}
  .site .home-featured-media img{height:calc(100% - 16px);width:calc(100% - 20px);max-width:calc(100% - 20px);max-height:205px}
  .site .home-featured-copy{padding:25px 27px 29px}
  .site .home-featured-copy h2{font-size:clamp(27px,5vw,33px)}
  .site .home-featured-deck{font-size:14px}
}
@media(max-width:520px){
  .site .home-featured-paths{justify-content:flex-start;gap:12px 20px}
  .site .home-featured-paths>span{width:100%;margin:0}
  .site .home-featured>.container{width:calc(100% - 30px)}
  .site .home-featured-topline{display:block}
  .site .home-featured-topline>p:last-child{margin-top:8px}
  .site a.home-featured-media{height:clamp(145px,43vw,185px);max-height:185px}
  .site .home-featured-media img{max-height:165px}
  .site .home-featured-copy{padding:23px 22px 27px}
  .site .home-featured-copy h2{font-size:clamp(26px,7vw,30px)}
}
@media(prefers-reduced-motion:reduce){.site a.home-featured-read{transition:none}}
/* About: four balanced proof cards per section, two columns on iPad and desktop. */
.site .about-tech-section .twocol{display:block}
.site .about-tech-section .twocol>div:first-child{max-width:920px;margin-bottom:26px}
.site .about-four-grid{
  display:grid;
  grid-template-columns:repeat(2,minmax(0,1fr));
  grid-auto-rows:auto;
  gap:18px;
  align-items:stretch;
}
.site .about-four-grid>.card{
  min-width:0;
  height:100%;
}
@media(max-width:700px){
  .site .about-four-grid{grid-template-columns:minmax(0,1fr);gap:15px}
}

/* AI Leadership / IBM foundation: four equal cards in two rows on tablet and desktop. */
.site .foundation-four-grid{
  display:grid;
  grid-template-columns:repeat(2,minmax(0,1fr));
  gap:18px;
  align-items:stretch;
}
.site .foundation-four-grid>.card{min-width:0;height:100%}
@media(max-width:700px){
  .site .foundation-four-grid{grid-template-columns:minmax(0,1fr);gap:15px}
}

/* AI & Data Governance: two-by-two evidence and research grids, including iPad. */
.site .governance-four-grid{
  display:grid;
  grid-template-columns:repeat(2,minmax(0,1fr));
  gap:18px;
  align-items:stretch;
}
.site .governance-four-grid>.card{
  min-width:0;
  height:100%;
  display:flex;
  flex-direction:column;
}
.site .governance-four-grid>.card .proof{margin-top:auto}
@media(max-width:700px){
  .site .governance-four-grid{grid-template-columns:minmax(0,1fr);gap:15px}
}


/* Contact-only final footer. The public Streamlit shell hides its native
   footer, so explicitly expose our semantic, in-page contact footer. */
.site footer.contact-footer{
  display:block!important;
  padding:38px 0 23px;
  background:#0b1220;
  color:#f5f6f8;
  border-top:1px solid rgba(229,170,124,.23);
}
.site .contactgrid.contactgrid-wide{
  display:block;
  max-width:1030px;
}
.site .contactgrid-wide .focus{
  display:grid;
  grid-template-columns:repeat(3,minmax(0,1fr));
  gap:12px;
}
.site .contactgrid-wide>div>p{
  max-width:890px;
}
.site .contactgrid-wide .focus>div{
  min-width:0;
  display:flex;
  align-items:center;
  min-height:70px;
  padding:16px 18px;
  font-size:13px;
}
.site .contact-footer-row{
  display:grid;
  grid-template-columns:minmax(210px,.75fr) minmax(0,1.65fr);
  align-items:center;
  gap:24px;
}
.site .contact-footer-intro{
  min-width:0;
}
.site .contact-footer-eyebrow{
  margin:0 0 9px;
  color:#e5aa7c;
  font-size:10px!important;
  font-weight:850;
  line-height:1.4;
  letter-spacing:.14em;
  text-transform:uppercase;
}
.site .contact-footer-intro p:last-child{
  margin:0;
  max-width:350px;
  color:#aeb8c5;
  font-size:13px;
  line-height:1.55;
}
.site .contact-footer-links{
  display:flex;
  flex-wrap:nowrap;
  justify-content:flex-end;
  align-items:center;
  gap:12px;
  min-width:0;
}
.site .contact-footer-links a{
  display:inline-flex;
  align-items:center;
  justify-content:center;
  flex:0 0 auto;
  min-height:46px;
  padding:12px 17px;
  border:1px solid rgba(255,255,255,.25);
  background:rgba(255,255,255,.035);
  border-radius:3px;
  color:#fff!important;
  font-size:13px;
  font-weight:740;
  white-space:nowrap;
  line-height:1.25;
  text-decoration:none;
  transition:background .15s ease,border-color .15s ease;
}
.site .contact-footer-links a:hover,
.site .contact-footer-links a:focus-visible{
  background:rgba(229,170,124,.1);
  border-color:#e5aa7c;
}
.site .contact-footer-email-short{display:none}
.site .contact-footer-copyright{
  margin:28px 0 0;
  padding-top:16px;
  border-top:1px solid rgba(255,255,255,.12);
  color:#8f9eac;
  font-size:11px;
  line-height:1.4;
}
@media(max-width:970px){
  .site .contact-footer-row{grid-template-columns:minmax(0,1fr);gap:22px}
  .site .contact-footer-links{justify-content:flex-start}
}
@media(max-width:850px){
  .site .contactgrid-wide .focus{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:620px){
  .site footer.contact-footer{padding:28px 0 18px}
  .site .contactgrid-wide .focus{grid-template-columns:minmax(0,1fr)}
  .site .contactgrid-wide .focus>div{min-height:0}
  .site .contact-footer-row{gap:18px}
  .site .contact-footer-links{gap:8px}
  .site .contact-footer-links a{min-height:42px;padding:9px 11px;font-size:12px}
  .site .contact-footer-email-full{display:none}
  .site .contact-footer-email-short{display:inline}
  .site .contact-footer-copyright{margin-top:22px}
}
@media(prefers-reduced-motion:reduce){
  .site .contact-footer-links a{transition:none}
}


/* October 2026 HBR business-leadership achievement — restrained editorial treatment. */
.site .hbr-latest-section{padding:54px 0 68px;background:#f8f6f2}
.site .hbr-latest-overline{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-bottom:18px;color:#806649;font-size:10px;font-weight:800;letter-spacing:.13em;text-transform:uppercase}
.site .hbr-latest-overline span:last-child{font-size:10px;font-weight:650;letter-spacing:.035em;text-transform:none}
.site .hbr-latest{display:grid;grid-template-columns:minmax(0,1fr) minmax(340px,.83fr);gap:36px;padding:clamp(28px,4vw,54px);background:#fff;border:1px solid #e4ded5;box-shadow:0 16px 46px rgba(15,29,43,.055)}
.site .hbr-latest-main,.site .hbr-latest-side{min-width:0}
.site .hbr-latest-issuer{display:flex;align-items:center;gap:11px;color:#7c583b;font-size:11px;font-weight:800;letter-spacing:.05em}
.site .hbr-latest-issuer i{display:inline-block;width:4px;height:4px;border-radius:50%;background:#b79574}
.site .hbr-latest h2{max-width:660px;margin:22px 0 20px;color:#152436;font:500 clamp(32px,4vw,52px)/1.06 Georgia,serif;letter-spacing:-.025em}
.site .hbr-latest h2 em{font-style:normal;color:#9b6d48}
.site .hbr-latest-lead{max-width:650px;color:#25394b;font-size:clamp(16px,1.5vw,19px);line-height:1.58}
.site .hbr-latest-context{max-width:640px;margin:18px 0 0;color:#607082;font-size:14px;line-height:1.76}
.site .hbr-latest-actions{display:flex;flex-wrap:wrap;align-items:center;gap:15px;margin-top:30px}
.site .hbr-latest-actions .btn{white-space:normal;text-align:center}
.site .hbr-latest-actions>span{max-width:260px;color:#7d858c;font-size:11px;line-height:1.5}
.site .hbr-latest-side{padding:5px 0 0 30px;border-left:1px solid #e7e1d9}
.site .hbr-latest-side-label{margin:0 0 18px;color:#857363;font-size:10px;font-weight:800;letter-spacing:.13em;text-transform:uppercase}
.site .hbr-course-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.site .hbr-course{min-height:155px;padding:19px;background:#faf8f5;border:1px solid #eae5dd}
.site .hbr-course>span{display:block;margin-bottom:14px;color:#a77d57;font-size:11px;font-weight:850;letter-spacing:.1em}
.site .hbr-course strong{display:block;color:#182c3f;font:500 20px/1.2 Georgia,serif}
.site .hbr-course p{margin:10px 0 0;color:#617080;font-size:12px;line-height:1.6}
.site .home-credential-strip{background:#f3f0eb;border-bottom:1px solid #e0d9d0}
.site .home-credential-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;padding-top:20px;padding-bottom:20px}
.site .home-credential-text{display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px;min-width:0}
.site .home-credential-tag{color:#9b6d48;font-size:10px;font-weight:850;letter-spacing:.10em;text-transform:uppercase}
.site .home-credential-text strong{color:#1c2d3e;font:500 19px/1.2 Georgia,serif}
.site .home-credential-text>span:last-child{color:#65717d;font-size:12px}
.site .home-credential-inner>a{flex:0 0 auto;color:#324963;font-size:12px;font-weight:800;text-decoration:none;white-space:nowrap}
.site .home-credential-inner>a:hover{text-decoration:underline}
@media(max-width:1060px){
  .site .hbr-latest{grid-template-columns:minmax(0,1fr);gap:24px}
  .site .hbr-latest-side{padding:22px 0 0;border-left:0;border-top:1px solid #e7e1d9}
}
@media(max-width:780px){
  .site .home-credential-inner{align-items:flex-start;flex-direction:column;gap:12px}
  .site .home-credential-text{flex-direction:column;align-items:flex-start;gap:5px}
  .site .hbr-latest-section{padding:36px 0 44px}
}
@media(max-width:540px){
  .site .hbr-latest-overline{flex-direction:column;align-items:flex-start;gap:5px}
  .site .hbr-course-grid{grid-template-columns:minmax(0,1fr)}
  .site .hbr-course{min-height:0}
}


/* Verified HBR certificate: letter-format evidence and compact program metadata. */
.site .hbr-latest{grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr);align-items:start}
.site .hbr-latest-courses{grid-column:1/-1;padding-top:25px;border-top:1px solid #e7e1d9}
.site .hbr-verified-details{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1px;margin-top:25px;background:#e5e0d8;border:1px solid #e5e0d8}
.site .hbr-verified-details>div{display:flex;flex-direction:column;gap:7px;min-width:0;min-height:76px;padding:15px;background:#fbfaf8}
.site .hbr-verified-details span{color:#7d6d5c;font-size:10px;font-weight:800;letter-spacing:.07em;text-transform:uppercase}
.site .hbr-verified-details strong{color:#203244;font-size:14px;font-weight:700;line-height:1.35;overflow-wrap:anywhere}
.site .hbr-verified-note{margin:18px 0 0;color:#607080;font-size:12px;line-height:1.7}
.site .hbr-latest .hbr-latest-side{padding:0;border:0}
.site .hbr-issued-certificate-image{display:block;overflow:hidden;padding:11px;background:#fff;border:1px solid #ded8cf;box-shadow:0 20px 50px rgba(31,37,45,.12);transition:box-shadow .2s ease}
.site .hbr-issued-certificate-image:hover{box-shadow:0 22px 58px rgba(31,37,45,.2)}
.site .hbr-issued-certificate-image img{display:block;width:100%;height:auto;aspect-ratio:2400/1855;object-fit:contain}
.site .hbr-issued-certificate-pending{display:flex;aspect-ratio:1772/928;flex-direction:column;justify-content:center;gap:12px;padding:35px;text-decoration:none;border:1px solid #dcd6ce;background:linear-gradient(145deg,#fdfcfb,#eceef3)}
.site .hbr-issued-certificate-pending strong{color:#1c2e42;font:500 clamp(20px,2.6vw,30px)/1.2 Georgia,serif}
.site .hbr-issued-certificate-pending span{color:#5b7187;font-size:12px}
.site .hbr-certificate-caption{margin:13px 0 0;color:#7b7d7f;font-size:11px;line-height:1.6}
.site .hbr-latest-courses .hbr-course-grid{grid-template-columns:repeat(4,minmax(0,1fr))}
.site .hbr-latest-courses .hbr-course{min-height:145px}
@media(max-width:1060px){
 .site .hbr-latest{grid-template-columns:minmax(0,1fr)}
 .site .hbr-latest-courses{grid-column:1}
 .site .hbr-latest-courses .hbr-course-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:540px){
 .site .hbr-verified-details{grid-template-columns:minmax(0,1fr)}
 .site .hbr-latest-courses .hbr-course-grid{grid-template-columns:minmax(0,1fr)}
 .site .hbr-latest-actions{align-items:stretch;flex-direction:column}
}

/* Executive AI Briefing article diagram — original decision framework. */
.site .article-body .executive-decision-intro{padding:22px 24px;border-left:4px solid var(--copper);background:#eee6db;margin:28px 0 32px}
.site .article-body .executive-decision-intro p{margin:0;color:#27313c}
.site .article-body .executive-capability-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:30px 0}
.site .article-body .executive-capability-card{padding:19px 20px;background:#fffdf8;border:1px solid rgba(17,21,27,.15);min-width:0}
.site .article-body .executive-capability-card .executive-capability-label{display:block;color:#ad5f39;font-size:10px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:9px}
.site .article-body .executive-capability-card strong{display:block;font:500 21px/1.23 Georgia,serif;color:#132238;margin-bottom:9px}
.site .article-body .executive-capability-card p{font-size:14px;line-height:1.65;margin:0;color:#515964}
.site .article-body .executive-judgment{padding:24px 26px;margin:34px 0;background:#111d2d;color:#fff}
.site .article-body .executive-judgment strong{display:block;color:#efbd99;font:700 11px/1.4 Inter,Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase}
.site .article-body .executive-judgment p{color:#e5eaf0;margin:14px 0 0}
.site .article-body .executive-sources{padding-top:20px;border-top:1px solid var(--line);font-size:13px;line-height:1.7}
.site .article-body .executive-sources a{color:#225375;text-underline-offset:3px}
@media(max-width:700px){.site .article-body .executive-capability-grid{grid-template-columns:minmax(0,1fr)}.site .article-body .executive-decision-intro,.site .article-body .executive-judgment{padding:20px}}

/* About photography: four aligned photos in one personal and family gallery.
   Desktop columns follow the originals' aspect ratios to keep a shared height
   with minimal cropping. On narrow screens the gallery remains swipeable. */
.site .about-family-gallery{
  display:grid;
  grid-template-columns:minmax(0,1.333fr) minmax(0,.667fr) minmax(0,.512fr) minmax(0,.725fr);
  align-items:stretch;
  gap:14px;
  margin:34px 0 28px;
}
.site .about-family-photo{
  margin:0;
  min-width:0;
  height:auto;
  box-sizing:border-box;
  overflow:hidden;
  background:#e7e1d8;
  border:1px solid rgba(21,31,45,.12);
}
.site .about-family-photo--portrait{aspect-ratio:1448/1086}
.site .about-family-photo--moments{aspect-ratio:1024/1536}
.site .about-family-photo--visit{aspect-ratio:1431/2798}
.site .about-family-photo--personal{aspect-ratio:1376/1899}
.site .about-family-photo img{
  display:block;
  width:100%;
  height:100%;
  object-fit:cover;
  object-position:center;
}
@media(max-width:620px){
  .site .about-family-gallery{
    --about-photo-height:clamp(280px,82vw,440px);
    display:flex;
    align-items:stretch;
    overflow-x:auto;
    overscroll-behavior-inline:contain;
    scroll-snap-type:x mandatory;
    -webkit-overflow-scrolling:touch;
    gap:12px;
    padding-bottom:12px;
    margin:24px 0;
  }
  .site .about-family-photo{
    flex:0 0 auto;
    width:auto;
    height:var(--about-photo-height);
    scroll-snap-align:start;
  }
  .site .about-family-photo img{object-fit:contain}
}

/* About: full-width multilingual leadership, restrained flag emblems.
   Country flags are only visual shorthand; language text stays explicit. */
.site .about-languages-section{
  padding:clamp(39px,4.3vw,57px) 0;
  background:radial-gradient(ellipse at 5% 0%,rgba(191,128,86,.08),transparent 45%),linear-gradient(125deg,#f7f2eb,#f0eae3);
  border-block:1px solid #e2d7ca;
}
.site .about-languages-layout{
  width:calc(100% - clamp(28px,5vw,96px));
  max-width:none;margin-inline:auto;display:grid;
  grid-template-columns:minmax(0,1fr);
  gap:clamp(20px,2.6vw,31px);
}
.site .about-languages-story{
  display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.15fr);
  gap:clamp(22px,4vw,72px);align-items:start;min-width:0;
}
.site .about-languages-intro,.site .about-languages-copy{min-width:0}
.site .about-languages-intro .eyebrow{
  color:#9d6241;letter-spacing:.17em;margin:0 0 12px;
}
.site .about-languages-intro h2{
  margin:0;color:#1d3041;max-width:740px;
  font:500 clamp(35px,3.8vw,54px)/1.09 Georgia,serif;
  letter-spacing:-.037em;text-wrap:balance;
}
.site .about-languages-copy>p{
  max-width:900px;color:#4e5c68;margin:0 0 11px;
  font-size:clamp(14px,1.1vw,16px);line-height:1.57;
}
.site .about-languages-takeaway{
  display:flex;flex-direction:column;gap:5px;
  max-width:900px;margin-top:12px;padding:12px 0 0 15px;
  border-top:1px solid #d8cbbd;border-left:2px solid #b27751;
}
.site .about-languages-takeaway>span{
  color:#a06442;font-size:9px;font-weight:850;
  letter-spacing:.12em;text-transform:uppercase;
}
.site .about-languages-takeaway>strong{
  color:#24394b;font-size:13px;line-height:1.45;font-weight:700;
}
.site .about-languages-profile{
  width:100%;max-width:none;min-width:0;
  padding:clamp(17px,2.2vw,29px);
  background:rgba(255,253,249,.93);
  border:1px solid #ded4c9;border-radius:11px;
  box-shadow:0 15px 34px rgba(36,44,51,.045);
}
.site .about-language-group-label{
  margin:0 0 12px;color:#9d6747;
  font-size:10px;font-weight:850;letter-spacing:.14em;text-transform:uppercase;
}
.site .about-language-group-label--secondary{
  margin-top:18px;padding-top:17px;border-top:1px solid #e8dfd6;
}
.site .about-language-grid{
  display:grid;grid-template-columns:repeat(4,minmax(0,1fr));
  gap:10px;align-items:stretch;
}
.site .about-language-grid--secondary{
  grid-template-columns:repeat(2,minmax(0,1fr));
}
.site .about-language-tile{
  display:flex;align-items:center;gap:12px;min-width:0;
  min-height:67px;padding:10px 12px;
  background:#fffefa;border:1px solid #e7dfd5;border-radius:8px;
}
.site .about-language-mark{
  position:relative;display:flex;align-items:center;justify-content:center;
  flex:0 0 50px;width:50px;height:37px;background:transparent;
  border:0;border-radius:0;
}
.site .about-language-flag{
  position:relative;display:block;flex:none;
  width:45px;height:30px;overflow:hidden;
  border:1px solid rgba(28,37,44,.16);border-radius:3px;
  box-shadow:0 1px 4px rgba(28,37,44,.16);
}
.site .about-language-flag--br{background:#168b48}
.site .about-language-flag--br::before{
  content:"";position:absolute;inset:3px;
  background:#f9d342;clip-path:polygon(50% 5%,97% 50%,50% 95%,3% 50%);
}
.site .about-language-flag--br::after{
  content:"";position:absolute;width:16px;height:16px;
  top:6px;left:13px;border-radius:50%;background:#244b9b;
  box-shadow:inset 0 0 0 1px rgba(255,255,255,.25);
}
.site .about-language-flag--it{
  background:linear-gradient(to right,#128e55 0 33.333%,#fff 33.333% 66.667%,#ce2b37 66.667% 100%);
}
.site .about-language-flag--gb{
  background:
    linear-gradient(90deg,transparent 43%,#c8102e 43% 57%,transparent 57%),
    linear-gradient(0deg,transparent 40%,#c8102e 40% 60%,transparent 60%),
    linear-gradient(90deg,transparent 35%,#fff 35% 65%,transparent 65%),
    linear-gradient(0deg,transparent 28%,#fff 28% 72%,transparent 72%),
    linear-gradient(33deg,transparent 44%,#c8102e 44% 49%,#fff 49% 55%,#c8102e 55% 60%,transparent 60%),
    linear-gradient(-33deg,transparent 44%,#c8102e 44% 49%,#fff 49% 55%,#c8102e 55% 60%,transparent 60%),
    #012169;
}
.site .about-language-flag--es{
  background:linear-gradient(to bottom,#aa2837 0 25%,#f5c641 25% 75%,#aa2837 75% 100%);
}
.site .about-language-flag--es::after{
  content:"";position:absolute;left:12px;top:10px;
  width:7px;height:10px;background:#b33339;
  border:1px solid #f8e4a7;border-radius:1px;
}
.site .about-language-flag--pl{
  background:linear-gradient(to bottom,#fff 0 50%,#dc3656 50% 100%);
}
.site .about-language-flag--se{background:#21679a}
.site .about-language-flag--se::before{
  content:"";position:absolute;left:13px;top:0;
  width:6px;height:100%;background:#f5c945;
}
.site .about-language-flag--se::after{
  content:"";position:absolute;left:0;top:12px;
  width:100%;height:6px;background:#f5c945;
}
.site .about-language-detail{
  display:flex;flex-direction:column;gap:5px;min-width:0;
}
.site .about-language-detail strong{
  color:#233447;font-size:14px;line-height:1.25;font-weight:750;
}
.site .about-language-detail>span{
  color:#69737d;font-size:11px;line-height:1.35;
}
.site .about-language-grid--secondary .about-language-tile{
  background:#faf8f4;border-color:#e9e4dc;
}
@media(max-width:1010px){
  .site .about-languages-story{
    grid-template-columns:minmax(0,1fr);gap:12px;
  }
  .site .about-languages-intro h2{max-width:950px}
  .site .about-languages-copy>p{max-width:950px}
}
@media(max-width:780px){
  .site .about-language-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:540px){
  .site .about-languages-section{padding:35px 0 42px}
  .site .about-languages-layout{width:calc(100% - 32px);gap:20px}
  .site .about-languages-intro h2{font-size:clamp(32px,8vw,43px)}
  .site .about-languages-copy>p{font-size:14px;line-height:1.55}
  .site .about-languages-profile{padding:18px 14px}
  .site .about-language-grid,.site .about-language-grid--secondary{
    grid-template-columns:minmax(0,1fr);gap:9px;
  }
  .site .about-language-tile{min-height:67px;padding:10px 12px}
  .site .about-language-mark{flex-basis:47px;width:47px;height:35px}
  .site .about-language-flag{width:42px;height:28px}
}
@media(max-width:360px){
  .site .about-language-detail strong{font-size:13px}
  .site .about-language-detail>span{font-size:11px}
}

/* About closing navigation — purposeful next step, not another site directory. */
.site .about-next{
  padding:clamp(66px,7vw,94px) 0 clamp(62px,7vw,91px);
  background:linear-gradient(148deg,#f8f5ef 0%,#f2ece4 100%);
  border-top:1px solid #ded4c8;
  color:#243549;
}
.site .about-next-header{
  display:grid;
  grid-template-columns:minmax(0,.94fr) minmax(0,.9fr);
  gap:clamp(30px,5vw,85px);
  align-items:end;
  margin-bottom:32px;
}
.site .about-next-header .eyebrow{
  margin:0 0 15px;
  color:#a46a47;
  font-size:10px;
  letter-spacing:.16em;
}
.site .about-next-header h2{
  margin:0;
  max-width:630px;
  color:#1c3042;
  font:500 clamp(37px,4.3vw,54px)/1.07 Georgia,serif;
  letter-spacing:-.036em;
  text-wrap:balance;
}
.site .about-next-header>p{
  max-width:490px;
  margin:0;
  color:#56616d;
  font-size:15px;
  line-height:1.75;
}
.site .about-next-grid{
  display:grid;
  grid-template-columns:repeat(3,minmax(0,1fr));
  align-items:stretch;
  gap:16px;
}
.site a.about-next-card{
  display:flex;
  flex-direction:column;
  position:relative;
  min-width:0;
  min-height:279px;
  padding:28px 26px 24px;
  overflow:hidden;
  border:1px solid #dfd5ca;
  border-radius:9px;
  background:#fffdfa;
  color:#243549!important;
  text-decoration:none!important;
  box-shadow:0 11px 27px rgba(27,42,56,.035);
  transition:border-color .18s ease,box-shadow .18s ease,transform .18s ease;
}
.site a.about-next-card::before{
  content:"";
  position:absolute;
  top:0;
  left:0;
  width:95px;
  height:3px;
  background:linear-gradient(90deg,#b17d58,#e2b89c);
}
.site a.about-next-card:hover{
  border-color:#b58a6a;
  box-shadow:0 17px 32px rgba(27,42,56,.10);
  transform:translateY(-2px);
}
.site a.about-next-card:focus-visible{
  outline:3px solid #a96e49;
  outline-offset:3px;
}
.site .about-next-card-head{
  display:flex;
  align-items:baseline;
  justify-content:space-between;
  gap:18px;
  margin-bottom:24px;
}
.site .about-next-card-category{
  color:#a06945;
  font-size:10px;
  line-height:1.4;
  font-weight:850;
  letter-spacing:.12em;
  text-transform:uppercase;
}
.site .about-next-card-number{
  color:#c9b9a9;
  font:500 31px/1 Georgia,serif;
}
.site .about-next-card-title{
  display:block;
  color:#1c3042;
  font:500 clamp(26px,2.6vw,34px)/1.12 Georgia,serif;
  letter-spacing:-.018em;
}
.site .about-next-card-description{
  display:block;
  flex:1 1 auto;
  color:#5a6671;
  margin:17px 0 26px;
  font-size:13px;
  line-height:1.67;
}
.site .about-next-card-action{
  display:flex;
  justify-content:space-between;
  gap:14px;
  align-items:center;
  padding-top:17px;
  border-top:1px solid #e8dfd5;
  color:#253b4d;
  font-size:12px;
  font-weight:800;
}
.site .about-next-card-arrow{
  display:inline-flex;
  align-items:center;
  justify-content:center;
  flex-shrink:0;
  width:28px;
  height:28px;
  border:1px solid #e3d4c8;
  border-radius:50%;
  color:#a16946;
  font-size:18px;
  font-weight:400;
  transition:background .18s ease;
}
.site a.about-next-card:hover .about-next-card-arrow{
  background:#f4e9de;
}
.site .about-next-contact{
  display:flex;
  flex-wrap:wrap;
  align-items:center;
  justify-content:space-between;
  gap:12px 24px;
  margin-top:30px;
  padding-top:20px;
  border-top:1px solid #dcd1c5;
  color:#68717b;
  font-size:13px;
}
.site .about-next-contact a{
  color:#253d51!important;
  font-weight:800;
  text-decoration:none!important;
  border-bottom:1px solid #b58463;
  padding-bottom:4px;
}
.site .about-next-contact a:hover{
  color:#a46d49!important;
}
@media(max-width:900px){
  .site .about-next-header{
    grid-template-columns:1fr;
    gap:18px;
  }
  .site .about-next-grid{
    grid-template-columns:1fr;
    gap:13px;
  }
  .site a.about-next-card{
    min-height:0;
    padding:24px;
  }
  .site .about-next-card-description{
    margin:13px 0 22px;
  }
  .site .about-next-card-head{
    margin-bottom:15px;
  }
}
@media(max-width:600px){
  .site .about-next{padding:54px 0 62px}
  .site .about-next-header h2{font-size:clamp(34px,8vw,43px)}
  .site .about-next-header>p{font-size:14px}
  .site .about-next-contact{
    align-items:flex-start;
    flex-direction:column;
    gap:12px;
  }
}
@media(prefers-reduced-motion:reduce){
  .site a.about-next-card,
  .site .about-next-card-arrow{transition:none}
  .site a.about-next-card:hover{transform:none}
}

/* Evidence cards: three balanced columns when space permits, never an empty
   third cell in the two-column viewport. Scoped to the new evidence sections. */
.site #leadership-in-practice,
.site #operating-evidence,
.site #governance-evidence,
.site #governance-research{
  padding-block:clamp(46px,5vw,68px);
}
.site #leadership-in-practice .head,
.site #operating-evidence .head,
.site #governance-evidence .head,
.site #governance-research .head{
  gap:clamp(16px,2.8vw,36px);
  align-items:start;
  margin-bottom:24px;
}
.site #leadership-in-practice .head h2,
.site #operating-evidence .head h2,
.site #governance-evidence .head h2,
.site #governance-research .head h2{
  font-size:clamp(32px,3.7vw,48px);
  line-height:1.08;
}
.site .evidence-cards-grid{
  display:grid;
  grid-template-columns:repeat(3,minmax(0,1fr));
  gap:16px;
  align-items:stretch;
}
.site .evidence-cards-grid>.card{
  min-width:0;
  min-height:0;
  padding:clamp(20px,2.35vw,27px);
}
.site .evidence-cards-grid>.card h3{
  margin:16px 0 11px;
  font-size:clamp(21px,2.25vw,26px);
}
.site .evidence-cards-grid>.card p:last-child{margin-bottom:0}
@media(min-width:800px) and (max-width:980px){
  .site .evidence-cards-grid{grid-template-columns:repeat(3,minmax(0,1fr))}
}
@media(min-width:701px) and (max-width:799px){
  .site .evidence-cards-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .site .evidence-cards-grid>.card:last-child{grid-column:1/-1}
}
@media(max-width:700px){
  .site .evidence-cards-grid{grid-template-columns:minmax(0,1fr);gap:12px}
  .site .evidence-cards-grid>.card:last-child{grid-column:auto}
}

/* Home leadership evidence: compact equal-weight 2x2, with each whole card
   linking directly to its corresponding anchored AI Leadership case. */
.site #leadership-in-practice{padding-block:clamp(32px,3.8vw,48px)}
.site #leadership-in-practice>.container{
  width:calc(100% - clamp(28px,5vw,88px));max-width:none;
}
.site #leadership-in-practice .head{
  display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);
  align-items:end;gap:clamp(18px,3vw,48px);margin-bottom:18px;
}
.site #leadership-in-practice .head .eyebrow{margin-bottom:9px}
.site #leadership-in-practice .head h2{
  font-size:clamp(28px,3vw,39px);line-height:1.1;max-width:690px;
}
.site #leadership-in-practice .head>p{
  margin:0;max-width:470px;font-size:13px;line-height:1.48;
}
.site #leadership-in-practice .home-evidence-grid{
  display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
  gap:12px;align-items:stretch;
}
.site #leadership-in-practice .home-evidence-grid>.card{
  padding:0;min-width:0;min-height:0;
}
.site #leadership-in-practice a.home-evidence-card-link{
  display:flex;flex-direction:column;min-width:0;height:100%;
  min-height:148px;padding:17px clamp(18px,2vw,26px) 15px;
  text-decoration:none!important;color:var(--ink)!important;
  transition:background-color .18s ease,border-color .18s ease;
}
.site #leadership-in-practice a.home-evidence-card-link:hover{
  background:var(--paper);
}
.site #leadership-in-practice a.home-evidence-card-link:focus-visible{
  outline:2px solid var(--copper);outline-offset:-3px;
}
.site #leadership-in-practice .home-evidence-card-link h3{
  margin:9px 0 6px;font-size:clamp(21px,1.9vw,25px);line-height:1.14;
}
.site #leadership-in-practice .home-evidence-card-link p{
  flex:1;margin:0 0 9px;font-size:12.5px;line-height:1.45;
}
.site #leadership-in-practice .home-evidence-card-cta{
  align-self:flex-start;color:var(--copper);
  font-size:11px;font-weight:750;line-height:1.4;
}
@media(max-width:700px){
  .site #leadership-in-practice{padding-block:30px}
  .site #leadership-in-practice .head{display:block;margin-bottom:16px}
  .site #leadership-in-practice .head h2{font-size:clamp(27px,7vw,34px)}
  .site #leadership-in-practice .head>p{margin-top:10px;font-size:12px}
  .site #leadership-in-practice .home-evidence-grid{
    grid-template-columns:minmax(0,1fr);gap:10px;
  }
  .site #leadership-in-practice a.home-evidence-card-link{
    min-height:0;padding:16px 17px 14px;
  }
  .site #leadership-in-practice .home-evidence-card-link h3{
    margin:8px 0 6px;font-size:22px;
  }
}
@media(prefers-reduced-motion:reduce){
  .site #leadership-in-practice a.home-evidence-card-link{transition:none}
}

/* AI Leadership: extended involvement as a quiet editorial list, not another
   grid of marketing cards. Desktop 2-column; natural reading order on mobile. */
.site #operating-evidence .additional-usecases{
  margin-top:clamp(36px,4.2vw,60px);
  padding-top:clamp(30px,3.8vw,48px);
  border-top:1px solid var(--line);
}
.site #operating-evidence .additional-usecases-intro{
  max-width:880px;
  margin-bottom:clamp(23px,3vw,36px);
}
.site #operating-evidence .additional-usecases-intro .eyebrow{
  margin-bottom:10px;
}
.site #operating-evidence .additional-usecases-intro h2{
  margin:0;
  max-width:850px;
  font:500 clamp(29px,3.2vw,42px)/1.13 Georgia,serif;
  letter-spacing:-.025em;
  color:var(--ink);
}
.site #operating-evidence .additional-usecases-intro>p:last-child{
  margin:15px 0 0;
  max-width:820px;
  color:var(--muted);
  font-size:clamp(13px,1.1vw,15px);
  line-height:1.7;
}
.site #operating-evidence .additional-usecases-grid{
  display:grid;
  grid-template-columns:repeat(2,minmax(0,1fr));
  column-gap:clamp(26px,5.5vw,86px);
  row-gap:clamp(22px,3vw,33px);
}
.site #operating-evidence .additional-usecases-group{
  min-width:0;
  padding-top:16px;
  border-top:1px solid rgba(17,21,27,.18);
}
.site #operating-evidence .additional-usecases-group h3{
  margin:0 0 16px;
  color:var(--copper);
  font:800 11px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Arial,sans-serif;
  letter-spacing:.09em;
  text-transform:uppercase;
}
.site #operating-evidence .additional-usecases-group ul{
  list-style:none;
  padding:0;
  margin:0;
  display:grid;
  gap:10px;
}
.site #operating-evidence .additional-usecases-group li{
  position:relative;
  margin:0;
  padding-left:18px;
  color:var(--ink);
  font-size:14px;
  line-height:1.5;
}
.site #operating-evidence .additional-usecases-group li::before{
  content:"";
  position:absolute;
  left:1px;
  top:.65em;
  width:5px;
  height:5px;
  border-radius:50%;
  background:var(--copper);
}
@media(max-width:700px){
  .site #operating-evidence .additional-usecases{margin-top:31px;padding-top:28px}
  .site #operating-evidence .additional-usecases-intro h2{font-size:clamp(27px,7vw,34px)}
  .site #operating-evidence .additional-usecases-intro>p:last-child{font-size:13px;line-height:1.65}
  .site #operating-evidence .additional-usecases-grid{
    grid-template-columns:minmax(0,1fr);
    row-gap:24px;
  }
  .site #operating-evidence .additional-usecases-group li{font-size:13.5px}
}
/* Some masked-domain mobile frames report a desktop-like CSS viewport. */
@media(max-device-width:700px){
  .site #operating-evidence .additional-usecases-grid{grid-template-columns:minmax(0,1fr)}
}

/* AI Leadership: progressive evidence, no new page or Home layout changes.
   Native details/summary remains usable without JavaScript and on masked mobile. */
.site #operating-evidence .evidence-context-links{
  display:flex;align-items:center;flex-wrap:wrap;gap:8px 18px;
  margin-top:20px;padding-top:15px;border-top:1px solid var(--line);
}
.site #operating-evidence .evidence-context-links>span{
  color:var(--muted);font:700 10px/1.5 Arial,sans-serif;
  letter-spacing:.08em;text-transform:uppercase;white-space:nowrap
}
.site #operating-evidence .evidence-context-links>a{
  color:var(--ink)!important;text-decoration:none;
  border-bottom:1px solid rgba(154,96,58,.58);
  font:650 12px/1.55 Arial,sans-serif;padding:4px 0;
  overflow-wrap:anywhere
}
.site #operating-evidence .evidence-context-links>a:hover{color:var(--copper)!important}
.site #operating-evidence .card[id]{scroll-margin-top:24px}
.site #operating-evidence .evidence-deep-dive{
  border-top:1px solid var(--line);margin-top:20px;padding-top:13px;
}
.site #operating-evidence .evidence-deep-dive>summary{
  display:flex;align-items:center;justify-content:space-between;gap:12px;
  cursor:pointer;list-style:none;color:var(--ink);
  font:700 12px/1.5 Arial,sans-serif;
  padding:5px 0;min-height:36px;overflow-wrap:anywhere;
}
.site #operating-evidence .evidence-deep-dive>summary::-webkit-details-marker{display:none}
.site #operating-evidence .evidence-deep-dive>summary::after{
  content:"+";flex:none;color:var(--copper);font:600 19px/1 Arial,sans-serif
}
.site #operating-evidence .evidence-deep-dive[open]>summary::after{content:"−"}
.site #operating-evidence .evidence-deep-dive>summary:focus-visible,
.site #operating-evidence .evidence-context-links>a:focus-visible{
  outline:2px solid var(--copper);outline-offset:3px;border-radius:2px
}
.site #operating-evidence .evidence-deep-dive-body{
  padding:12px 0 1px;overflow-wrap:anywhere
}
.site #operating-evidence .evidence-deep-dive-body p{
  margin:0 0 12px;font-size:13px;line-height:1.62;color:var(--muted)
}
.site #operating-evidence .evidence-deep-dive-body p strong{color:var(--ink)}
.site #operating-evidence .evidence-deep-dive-body .evidence-illustration{
  border-left:2px solid var(--copper);padding-left:12px
}
.site #operating-evidence .evidence-deep-dive-body .evidence-boundary{
  color:var(--muted);font-size:12px
}
@media(max-width:700px){
  .site #operating-evidence .evidence-context-links{gap:6px 14px}
  .site #operating-evidence .evidence-context-links>span{flex-basis:100%}
  .site #operating-evidence .evidence-deep-dive>summary{min-height:44px}
  .site #operating-evidence .evidence-deep-dive-body p{font-size:13px;line-height:1.58}
}

/* Portfolio-wide continuation footer: compact, edge-to-edge within page gutters.
   Keep exactly three contextual destinations and use the same rules on native
   Streamlit account pages, which copy this shared CSS after the base styles. */
.site .about-next.portfolio-next{
  padding:clamp(27px,3.1vw,42px) 0 clamp(25px,3vw,39px);
}
.site .portfolio-next>.container{
  width:calc(100% - clamp(30px,5vw,88px));
  max-width:none;
  margin-inline:auto;
}
.site .portfolio-next .about-next-header{
  display:grid;
  grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);
  align-items:end;
  gap:clamp(14px,3vw,52px);
  margin-bottom:19px;
}
.site .portfolio-next .about-next-header .eyebrow{
  margin-bottom:7px;
  font-size:9px;
}
.site .portfolio-next .about-next-header h2{
  max-width:none;
  font-size:clamp(26px,2.6vw,36px);
  line-height:1.11;
}
.site .portfolio-next .about-next-header>p{
  max-width:650px;
  font-size:13px;
  line-height:1.5;
}
.site .portfolio-next .about-next-grid{
  display:grid;
  grid-template-columns:repeat(3,minmax(0,1fr));
  align-items:stretch;
  gap:clamp(10px,1.25vw,16px);
}
.site .portfolio-next a.about-next-card{
  min-height:0;
  padding:17px clamp(14px,1.6vw,23px) 14px;
  border-radius:6px;
}
.site .portfolio-next a.about-next-card::before{
  width:65px;
  height:2px;
}
.site .portfolio-next .about-next-card-head{
  margin-bottom:9px;
  gap:10px;
}
.site .portfolio-next .about-next-card-category{
  font-size:9px;
  line-height:1.35;
}
.site .portfolio-next .about-next-card-number{
  font-size:20px;
}
.site .portfolio-next .about-next-card-title{
  font-size:clamp(19px,1.8vw,24px);
  line-height:1.16;
}
.site .portfolio-next .about-next-card-description{
  margin:8px 0 13px;
  font-size:12px;
  line-height:1.5;
}
.site .portfolio-next .about-next-card-action{
  gap:10px;
  padding-top:10px;
  font-size:11px;
}
.site .portfolio-next .about-next-card-arrow{
  width:24px;
  height:24px;
  font-size:15px;
}
.site .portfolio-next .about-next-contact{
  margin-top:16px;
  padding-top:13px;
  gap:10px 20px;
  font-size:12px;
}
@media(max-width:820px){
  .site .portfolio-next .about-next-header{
    grid-template-columns:minmax(0,1fr);
    gap:7px;
  }
  .site .portfolio-next .about-next-header h2{
    font-size:clamp(25px,3.8vw,32px);
  }
}
@media(min-width:721px){
  .site .portfolio-next .about-next-grid{
    grid-template-columns:repeat(3,minmax(0,1fr));
  }
}
@media(min-width:541px) and (max-width:720px){
  .site .portfolio-next .about-next-grid{
    grid-template-columns:repeat(2,minmax(0,1fr));
  }
  .site .portfolio-next .about-next-grid>a.about-next-card:last-child{
    grid-column:1/-1;
  }
}
/* A masked branded frame can report desktop layout width on a small tablet. */
@media(min-device-width:541px) and (max-device-width:720px){
  .site .portfolio-next .about-next-grid{
    grid-template-columns:repeat(2,minmax(0,1fr));
  }
  .site .portfolio-next .about-next-grid>a.about-next-card:last-child{
    grid-column:1/-1;
  }
}
@media(max-width:540px){
  .site .about-next.portfolio-next{padding:26px 0 25px}
  .site .portfolio-next>.container{width:calc(100% - 28px)}
  .site .portfolio-next .about-next-header{margin-bottom:14px}
  .site .portfolio-next .about-next-header h2{font-size:26px}
  .site .portfolio-next .about-next-header>p{font-size:12px}
  .site .portfolio-next .about-next-grid{
    grid-template-columns:minmax(0,1fr);
    gap:9px;
  }
  .site .portfolio-next a.about-next-card{
    min-height:0;
    padding:14px 15px 12px;
  }
  .site .portfolio-next .about-next-card-head{margin-bottom:5px}
  .site .portfolio-next .about-next-card-title{font-size:20px}
  .site .portfolio-next .about-next-card-description{
    margin:6px 0 10px;
    font-size:11px;
    line-height:1.4;
  }
  .site .portfolio-next .about-next-card-action{padding-top:8px}
  .site .portfolio-next .about-next-contact{
    align-items:flex-start;
    flex-direction:column;
    margin-top:13px;
    padding-top:12px;
  }
}
@media(prefers-reduced-motion:reduce){
  .site .portfolio-next a.about-next-card{transition:none}
}


/* Speaking & Publications: keep all three real evidence records visible.
   Publications and Recognition have three items, not a two-column orphan.
   Equal media heights also prevent the tall magazine cover from making
   adjacent cards appear empty on tablet. Do not crop the full magazine cover. */
.site .presence-evidence-section{
  padding-block:clamp(42px,5vw,66px);
}
.site .presence-evidence-section .head{margin-bottom:clamp(17px,2.5vw,26px)}
.site .presence-evidence-grid{
  display:grid;
  grid-template-columns:repeat(3,minmax(0,1fr));
  align-items:stretch;
  gap:clamp(12px,1.6vw,18px);
}
.site .presence-evidence-grid>.presence-card{
  min-width:0;
  min-height:0;
  height:100%;
}
.site .presence-evidence-grid .presence-media,
.site .presence-evidence-grid .presence-media.portrait-cover{
  box-sizing:border-box;
  height:clamp(185px,21vw,230px);
  aspect-ratio:auto;
}
.site .presence-evidence-grid .presence-media.portrait-cover{
  display:flex;
  justify-content:center;
  padding:8px;
  background:#162c41;
}
.site .presence-evidence-grid .presence-media.portrait-cover img{
  width:100%;
  height:100%;
  object-fit:contain;
  object-position:center;
}
.site .presence-evidence-grid .presence-body{
  padding:clamp(16px,2vw,23px);
}
.site .presence-evidence-grid .presence-body h3{
  margin:12px 0 8px;
  font-size:clamp(21px,2.2vw,25px);
}
.site .presence-evidence-grid .presence-body p{
  font-size:13px;
  line-height:1.55;
}
/* At narrower tablet widths the third real item occupies the entire row.
   A compact horizontal layout turns that space into useful content. */
@media(min-width:701px) and (max-width:839px){
  .site .presence-evidence-grid{
    grid-template-columns:repeat(2,minmax(0,1fr));
  }
  .site .presence-evidence-grid>.presence-card:last-child{
    grid-column:1/-1;
    display:grid;
    grid-template-columns:minmax(0,.78fr) minmax(0,1.22fr);
    align-items:stretch;
  }
  .site .presence-evidence-grid>.presence-card:last-child>.presence-media{
    height:100%;
    min-height:195px;
    max-height:270px;
    border-bottom:0;
    border-right:1px solid var(--line);
  }
}
@media(max-width:700px){
  .site .presence-evidence-grid{
    grid-template-columns:minmax(0,1fr);
    gap:12px;
  }
  .site .presence-evidence-grid>.presence-card:last-child{
    grid-column:auto;
    display:flex;
  }
  .site .presence-evidence-grid .presence-media,
  .site .presence-evidence-grid .presence-media.portrait-cover{
    height:215px;
  }
  .site .presence-evidence-grid .presence-body{padding:18px}
}

/* End shared portfolio continuation footer. */

/* Contact direct routes: avoid an orphan third card and unused grid cell.
   Scoped to Contact; do not change other portfolio grids. */
.site #contact-pathways{
  padding-block:clamp(46px,5vw,70px);
}
.site #contact-pathways .head{
  margin-bottom:24px;
  gap:clamp(18px,3vw,38px);
  align-items:start;
}
.site #contact-pathways .head h2{
  font-size:clamp(34px,4vw,50px);
}
.site #contact-pathways .contact-pathways-grid{
  display:grid;
  grid-template-columns:repeat(3,minmax(0,1fr));
  gap:16px;
  align-items:stretch;
}
.site #contact-pathways .contact-pathways-grid>.card{
  min-width:0;
  padding:clamp(21px,2.3vw,28px);
}
.site #contact-pathways .contact-pathways-grid>.card h3{
  margin:18px 0 10px;
  font-size:clamp(22px,2.4vw,27px);
}
.site #contact-pathways .contact-pathways-grid>.card p:last-child{
  margin-bottom:0;
}
@media(min-width:701px) and (max-width:849px){
  .site #contact-pathways .contact-pathways-grid{
    grid-template-columns:repeat(2,minmax(0,1fr));
  }
  .site #contact-pathways .contact-pathways-grid>.card:last-child{
    grid-column:1/-1;
  }
}
@media(max-width:700px){
  .site #contact-pathways .contact-pathways-grid{
    grid-template-columns:minmax(0,1fr);
    gap:12px;
  }
  .site #contact-pathways .contact-pathways-grid>.card:last-child{
    grid-column:auto;
  }
}

/* AI Leadership: three recent mandates, followed by two wider earlier mandates.
   Fill every row without changing any other grid on the portfolio. */
.site #career-experience .career-mandates-grid{
  grid-template-columns:repeat(6,minmax(0,1fr));
  gap:18px;
}
.site #career-experience .career-mandates-grid>.card{
  grid-column:span 2;
  min-width:0;
}
.site #career-experience .career-mandate-location{
  display:block;
  color:var(--muted);
  font-size:12px;
  line-height:1.45;
  margin-top:5px;
}
.site #career-experience .career-mandates-grid>.card h3{
  margin-top:16px;
}
.site #career-experience .career-mandates-grid>.card:nth-child(n+4){
  grid-column:span 3;
}
@media(max-width:980px){
  .site #career-experience .career-mandates-grid{
    grid-template-columns:repeat(2,minmax(0,1fr));
  }
  .site #career-experience .career-mandates-grid>.card:nth-child(n){
    grid-column:auto;
  }
  .site #career-experience .career-mandates-grid>.card:last-child{
    grid-column:1/-1;
  }
}
@media(max-width:700px){
  .site #career-experience .career-mandates-grid{
    grid-template-columns:minmax(0,1fr);
    gap:12px;
  }
  .site #career-experience .career-mandates-grid>.card:nth-child(n){
    grid-column:auto;
  }
}

</style>
"""
