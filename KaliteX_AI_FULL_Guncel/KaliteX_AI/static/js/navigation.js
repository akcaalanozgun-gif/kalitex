(function(){
  const searchInput=document.getElementById('globalSearchInput');
  const palette=document.getElementById('commandPalette');
  const paletteInput=document.getElementById('paletteInput');
  const paletteResults=document.getElementById('paletteResults');
  const closeBtn=document.querySelector('[data-close-palette]');
  const shortcuts=[
    {title:'Yeni Kalite Kontrol',meta:'Yeni kontrol kaydı aç',url:'/quality/new'},
    {title:'Uygunsuzluk Aç',meta:'Risk ve aksiyon kaydı oluştur',url:'/nonconformity'},
    {title:'Dashboard',meta:'Operasyon paneline dön',url:'/dashboard'},
    {title:'Admin Paneli',meta:'Kullanıcı ve sistem yönetimi',url:'/admin'}
  ];
  function openPalette(){if(!palette)return;palette.hidden=false;paletteInput.value='';render(shortcuts);setTimeout(()=>paletteInput.focus(),20)}
  function closePalette(){if(palette)palette.hidden=true}
  function render(items){if(!paletteResults)return;paletteResults.innerHTML=items.map(i=>`<a class="kx-command-result" href="${i.url}"><strong>${i.title}</strong><small>${i.meta||''}</small></a>`).join('')||'<div class="kx-command-result"><strong>Sonuç yok</strong><small>Farklı bir terim deneyin.</small></div>'}
  document.addEventListener('keydown',function(e){
    if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();openPalette()}
    if(e.key==='Escape')closePalette();
  });
  if(closeBtn)closeBtn.addEventListener('click',closePalette);
  if(searchInput){searchInput.addEventListener('keydown',function(e){if(e.key==='Escape')searchInput.blur()})}
  let timer=null;
  if(paletteInput){paletteInput.addEventListener('input',function(){
    const q=paletteInput.value.trim();
    clearTimeout(timer);
    if(q.length<2){render(shortcuts.filter(x=>(x.title+x.meta).toLowerCase().includes(q.toLowerCase())));return}
    timer=setTimeout(function(){
      fetch('/search?q='+encodeURIComponent(q)+'&format=json',{headers:{Accept:'application/json'}})
        .then(r=>r.json())
        .then(data=>render(data.results.map(x=>({title:x.title,meta:x.type+' · '+x.meta,url:x.url})).concat(shortcuts.filter(x=>(x.title+x.meta).toLowerCase().includes(q.toLowerCase())))))
        .catch(()=>render(shortcuts.filter(x=>(x.title+x.meta).toLowerCase().includes(q.toLowerCase()))));
    },180);
  })}
})();
