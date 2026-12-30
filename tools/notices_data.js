(async()=>{
  /* Supabase 연결: config.js 에 주소와 공개 키를 넣으면 동작해요. */
  const CFG=window.USO_CONFIG||{},BUCKET="notice-images",CACHE_KEY="uso:notices:v1";
  const ok=CFG.supabaseUrl&&CFG.supabaseAnonKey&&window.supabase;
  const fromRow=r=>({id:r.id,cat:r.cat,title:r.title,sub:r.sub||"",body:r.body||"",date:r.date||"",link:r.link||"",pinned:!!r.pinned,img_path:r.img_path||null,imgUrl:r.img_path&&sb?sb.storage.from(BUCKET).getPublicUrl(r.img_path).data.publicUrl:"",createdAt:Date.parse(r.created_at)||0});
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
  const openLogin=async()=>{const {data}=await sb.auth.getSession();if(data.session){await sb.auth.signOut();return}$("lMsg").textContent="";openM(lg);$("lEmail").focus()};
  $("aLink").addEventListener("click",e=>{e.preventDefault();openLogin()});
  $("nOut").addEventListener("click",()=>sb.auth.signOut());
  if(location.hash==="#admin")openLogin();
  addEventListener("hashchange",()=>{if(location.hash==="#admin")openLogin()});
  $("lForm").addEventListener("submit",async e=>{e.preventDefault();const m=$("lMsg"),b=$("lBtn");b.disabled=true;m.style.color="#0a63b8";m.textContent="로그인하는 중이에요...";
    const {error}=await sb.auth.signInWithPassword({email:$("lEmail").value.trim(),password:$("lPw").value});
    b.disabled=false;if(error){m.style.color="#c0331a";m.textContent="이메일 또는 비밀번호가 맞지 않아요.";return}
    $("lPw").value="";closeM(lg);document.getElementById("news").scrollIntoView()});
  sb.auth.onAuthStateChange((ev,session)=>{setTimeout(()=>setAdmin(session),0)});
  /* 이미지 줄이기: 휴대폰 사진도 가볍게 (긴 변 1600px, JPEG) */
  const shrink=f=>new Promise(res=>{const u=URL.createObjectURL(f),im=new Image();im.onload=()=>{const k=Math.min(1,1600/Math.max(im.width,im.height)),c=document.createElement("canvas");c.width=Math.round(im.width*k);c.height=Math.round(im.height*k);c.getContext("2d").drawImage(im,0,0,c.width,c.height);URL.revokeObjectURL(u);c.toBlob(b=>res(b||f),"image/jpeg",.85)};im.onerror=()=>res(f);im.src=u});
  NSTORE.save=async(id,rec,file,m)=>{
    if(file){m.textContent="이미지를 올리는 중이에요...";const blob=await shrink(file);const path=`${new Date().toISOString().slice(0,7)}/${Date.now().toString(36)}${Math.random().toString(36).slice(2,6)}.jpg`;
      const {error}=await sb.storage.from(BUCKET).upload(path,blob,{contentType:"image/jpeg",upsert:false});if(error)throw new Error("이미지를 올리지 못했어요");rec.img_path=path}
    const row={cat:rec.cat,title:rec.title,sub:rec.sub,body:rec.body,date:rec.date,link:rec.link,pinned:rec.pinned,img_path:rec.img_path||null,updated_at:new Date().toISOString()};
    const q=id?sb.from("notices").update(row).eq("id",id):sb.from("notices").insert(row);
    const {error}=await q;if(error)throw new Error(error.message.includes("row-level")?"관리자 권한이 없어요":"저장에 실패했어요");
    await load()};
  NSTORE.remove=async id=>{const {error}=await sb.from("notices").delete().eq("id",id);if(error)throw new Error("삭제 권한이 없어요");await load()};
  NSTORE.ready=true;
  await load();
  addEventListener("online",load);
})();
