
(() => {
 const drawer=document.getElementById('navigation-drawer');
 const toggle=document.getElementById('menu-toggle');
 const close=document.getElementById('menu-close');
 function openMenu(){drawer.showModal();document.body.classList.add('menu-open');toggle.setAttribute('aria-expanded','true');close.focus();}
 function closeMenu(){if(drawer.open)drawer.close();}
 toggle.addEventListener('click',openMenu);
 close.addEventListener('click',closeMenu);
 drawer.addEventListener('close',()=>{document.body.classList.remove('menu-open');toggle.setAttribute('aria-expanded','false');toggle.focus({preventScroll:true});});
 drawer.addEventListener('click',e=>{if(e.target===drawer||e.target.closest('a'))closeMenu();});
 window.addEventListener('hashchange',closeMenu);
})();
