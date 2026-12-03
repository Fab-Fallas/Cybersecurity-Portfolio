'use strict';
const filters=document.querySelector('.filters');
const buttons=[...document.querySelectorAll('[data-filter]')];
const cards=[...document.querySelectorAll('[data-category]')];
const status=document.querySelector('#filter-status');
if(filters){filters.hidden=false;buttons.forEach(button=>button.addEventListener('click',()=>{const selected=button.dataset.filter;buttons.forEach(b=>b.setAttribute('aria-pressed',String(b===button)));let count=0;cards.forEach(card=>{const show=selected==='all'||card.dataset.category.split(' ').includes(selected);card.hidden=!show;if(show)count++;});status.textContent=count+' projects shown.';}));}
