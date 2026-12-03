'use strict';
const filters=document.querySelector('.filters');
const buttons=[...document.querySelectorAll('[data-filter]')];
const cards=[...document.querySelectorAll('[data-category]')];
const status=document.querySelector('#filter-status');
if(filters){filters.hidden=false;buttons.forEach(button=>button.addEventListener('click',()=>{const selected=button.dataset.filter;buttons.forEach(b=>b.setAttribute('aria-pressed',String(b===button)));let count=0;cards.forEach(card=>{const show=selected==='all'||card.dataset.category.split(' ').includes(selected);card.hidden=!show;if(show)count++;});status.textContent=count+' projects shown.';}));}
// Preview links point to the existing review branch. After merging, use ?release=main
// or update the branch setting here and in the static HTML before publishing.
const release=new URLSearchParams(location.search).get('release')==='main';
if(release){const base='https://github.com/Fab-Fallas/Cybersecurity-Portfolio';document.querySelectorAll('[data-repo-path]').forEach(a=>{a.href=base+'/blob/main/'+a.dataset.repoPath;});document.querySelectorAll('[data-repo-root]').forEach(a=>{a.href=base;});}
