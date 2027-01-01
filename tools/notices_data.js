(async()=>{
  /* Supabase 연결: config.js 에 주소와 공개 키를 넣으면 동작해요. */
  const CFG=window.USO_CONFIG||{},BUCKET="notice-images",CACHE_KEY="uso:notices:v1";
  const ok=CFG.supabaseUrl&&CFG.supabaseAnonKey&&window.supabase;
  const fromRow=r=>({id:r.id,cat:r.cat,title:r.title,sub:r.sub||"",body:r.body||"",date:r.date||"",link:r.link||"",pinned:!!r.pinned,imgs:(Array.isArray(r.img_paths)&&r.img_paths.length?r.img_paths:r.img_path?[r.img_path]:[]).map(path=>({path,url:/^site:img\/[\w\/.-]+$/.test(path)?path.slice(5):sb.storage.from(BUCKET).getPublicUrl(path).data.publicUrl})),createdAt:Date.parse(r.created_at)||0});
  const showCached=msg=>{try{const c=JSON.parse(localStorage.getItem(CACHE_KEY)||"null");if(c&&c.length){posts=c;loaded=true;loadErr="";drawNews();return true}}catch(e){}loaded=true;loadErr=msg;drawNews();return false};
  if(!ok){showCached("소식 게시판을 준비하고 있어요. 네이버 블로그에서도 소식을 볼 수 있어요.");return}
  const sb=window.supabase.createClient(CFG.supabaseUrl,CFG.supabaseAnonKey);
  const load=async()=>{
    const timer=setTimeout(()=>{if(!loaded)showCached("인터넷 연결을 확인해 주세요.")},10000);
    const {data,error}=await sb.from("notices").select("*").order("date",{ascending:false}).limit(100);
    clearTimeout(timer);
    if(error){showCached("잠시 후 다시 열어 주세요.");return}
    posts=data.map(fromRow);loaded=true;loadErr="";drawNews();
    try{localStorage.setItem(CACHE_KEY,JSON.stringify(posts))}catch(e){}
  };
  /* 관리자 로그인 */
  const setAdmin=async session=>{
    let a=false;if(session){const {data}=await sb.rpc("is_admin");a=data===true}
    isAdmin=a;$("nNew").hidden=!a;$("nOut").hidden=!session;$("aLink").textContent=session?"관리자 로그아웃":"관리자 로그인";
    if(session&&!a)$("nOutMsg").textContent="관리자로 등록되지 않은 계정이에요.";else $("nOutMsg").textContent="";
    drawNews();
  };
  const lg=$("nlogin");
  const ID_KEY="uso:admin-id";
  const openLogin=async()=>{const {data}=await sb.auth.getSession();if(data.session){await sb.auth.signOut();return}
    let saved="";try{saved=localStorage.getItem(ID_KEY)||""}catch(e){}
    $("lEmail").value=saved||$("lEmail").value;$("lSave").checked=!!saved;$("lMsg").textContent="";openM(lg);(saved?$("lPw"):$("lEmail")).focus()};
  $("aLink").addEventListener("click",e=>{e.preventDefault();openLogin()});
  $("nOut").addEventListener("click",()=>sb.auth.signOut());
  if(location.hash==="#admin")openLogin();
  addEventListener("hashchange",()=>{if(location.hash==="#admin")openLogin()});
  $("lForm").addEventListener("submit",async e=>{e.preventDefault();const m=$("lMsg"),b=$("lBtn");b.disabled=true;m.style.color="#0a63b8";m.textContent="로그인하는 중이에요...";
    const {error}=await sb.auth.signInWithPassword({email:$("lEmail").value.trim(),password:$("lPw").value});
    b.disabled=false;if(error){m.style.color="#c0331a";m.textContent="이메일 또는 비밀번호가 맞지 않아요.";return}
    try{if($("lSave").checked)localStorage.setItem(ID_KEY,$("lEmail").value.trim());else localStorage.removeItem(ID_KEY)}catch(e){}
    try{if(window.PasswordCredential&&navigator.credentials?.store)await navigator.credentials.store(new PasswordCredential(e.target))}catch(e){}
    $("lPw").value="";closeM(lg);document.getElementById("news").scrollIntoView()});
  sb.auth.onAuthStateChange((ev,session)=>{setTimeout(()=>setAdmin(session),0)});
  /* 이미지 줄이기: 휴대폰 사진도 가볍게 (긴 변 1600px, JPEG) */
  const shrink=f=>new Promise(res=>{const u=URL.createObjectURL(f),im=new Image();im.onload=()=>{const k=Math.min(1,1600/Math.max(im.width,im.height)),c=document.createElement("canvas");c.width=Math.round(im.width*k);c.height=Math.round(im.height*k);c.getContext("2d").drawImage(im,0,0,c.width,c.height);URL.revokeObjectURL(u);c.toBlob(b=>res(b||f),"image/jpeg",.85)};im.onerror=()=>res(f);im.src=u});
  const newPath=()=>`${new Date().toISOString().slice(0,7)}/${Date.now().toString(36)}${Math.random().toString(36).slice(2,6)}.jpg`;
  const dropFiles=paths=>{paths=paths.filter(p=>!p.startsWith("site:"));if(paths.length)sb.storage.from(BUCKET).remove(paths).catch(()=>{})};
  NSTORE.save=async(id,rec,imgs,m)=>{
    const todo=imgs.filter(x=>x.file).length;let done=0;const paths=[],uploaded=[];
    try{for(const x of imgs){
      if(!x.file){paths.push(x.path);continue}
      m.textContent=`사진을 올리는 중이에요 (${++done}/${todo})...`;
      const path=newPath(),{error}=await sb.storage.from(BUCKET).upload(path,await shrink(x.file),{contentType:"image/jpeg",upsert:false});
      if(error)throw new Error("사진을 올리지 못했어요");paths.push(path);uploaded.push(path)}
    m.textContent="저장하는 중이에요...";
    const row={...rec,img_paths:paths,img_path:paths[0]||null,updated_at:new Date().toISOString()};
    const {error}=await(id?sb.from("notices").update(row).eq("id",id):sb.from("notices").insert(row));
    if(error)throw new Error(/img_paths/.test(error.message)?"Supabase에 사진 여러 장 설정이 아직 없어요":/row-level|permission/.test(error.message)?"관리자 권한이 없어요":"저장에 실패했어요");
    }catch(e){dropFiles(uploaded);throw e}
    const old=id?posts.find(p=>p.id===id):null;
    if(old)dropFiles(old.imgs.map(x=>x.path).filter(p=>!paths.includes(p)));
    imgs.forEach(x=>x.file&&URL.revokeObjectURL(x.url));
    await load()};
  NSTORE.remove=async id=>{const old=posts.find(p=>p.id===id);const {error}=await sb.from("notices").delete().eq("id",id);if(error)throw new Error("삭제 권한이 없어요");if(old)dropFiles(old.imgs.map(x=>x.path));await load()};
  NSTORE.ready=true;
  await load();
  addEventListener("online",load);
})();
