const paths = {
  map:'M2 5l7-3 6 3 7-3v17l-7 3-6-3-7 3ZM9 2v17m6-14v17',
  tag:'M3 3h9l10 10-9 9L3 12ZM9 8a1 1 0 1 1-2 0 1 1 0 1 1 2 0Z',
  calc:'M6 2h12q2 0 2 2v16q0 2-2 2H6q-2 0-2-2V4q0-2 2-2ZM8 6h8v3H8zM8 13h.1M12 13h.1M16 13h.1M8 17h.1M12 17h.1M16 17h.1',
  chart:'M3 3v18h18M8 16v-5m5 5V5m5 11V9',
  bookmark:'M6 3h12q1 0 1 1v17l-7-5-7 5V4q0-1 1-1Z',
  pin:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0Z',
  reset:'M3 10A9 9 0 1 1 4 17M3 4v6h6',
  building:'M2 21h20M5 21V4q0-2 2-2h8v19M15 9h5v12M8.5 6h.1m3 0h.1M8.5 10h.1m3 0h.1M8.5 14h.1m3 0h.1M9 21v-3h2v3',
  home:'M2 11 12 3l10 8m-18-1v10q0 1 1 1h5v-7h4v7h5q1 0 1-1V10',
  down:'m6 9 6 6 6-6', area:'M9 3H3v6m12-6h6v6M3 15v6h6m6 0h6v-6M8 16l8-8m-4 0h4v4M8 12v4h4',
  calendar:'M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM7 3v4m10-4v4M3 10h18M7 14h1m4 0h1m3 0h1M7 17h1m4 0h1',
  layers:'m2 7 10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5',
  arrow:'M4 12h16m-6-6 6 6-6 6',info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 11v6m0-10v.2',
  minus:'M5 12h14',plus:'M5 12h14M12 5v14',close:'m6 6 12 12M6 18 18 6',
  search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM15 15l6 6'
}
function icon(name) {
  return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[name]+'"/></svg>'
}
function money(value) {
  return value >= 1 ? '₹'+value.toFixed(2)+' Cr' : '₹'+(value*100).toFixed(1)+' L'
}
function rupees(n) {return '₹'+Math.round(n).toLocaleString('en-IN')}
function title(s) {return s.replace(/\b\w|(?<=\d)[a-z]/g, c=>c.toUpperCase())}
export default function dashboard({parentElement,data,setTriggerValue,setStateValue}) {
  const root=parentElement.querySelector('#nest')
  const $=selector=>root.querySelector(selector)
  const all=selector=>root.querySelectorAll(selector)
  const {options,example,markets}=data
  const form=$('#details'), modal=$('dialog'), sector=$('#sector'), list=$('#locations')
  const counters={bedRoom:'Bedrooms',bathroom:'Bathrooms',balcony:'Balconies'}
  const locations=[...options.sector].sort((a,b)=>a.localeCompare(b,'en',{numeric:true}))
  const state=root.state ??= {details:data.result.details}
  const storageKey='nestwise-estimates-v1'
  const submit=$('#submit')
  let stored=[]
  try {
    const entries=JSON.parse(localStorage.getItem(storageKey)||'[]')
    stored=entries.filter(r=>r && Number.isFinite(r.price) && r.details && locations.includes(r.details.sector))
  } catch {}
  const result=data.result
  const same=(a,b)=>Object.keys(options).every(k=>a[k]===b[k])

  function showError(message) {
    $('#error').hidden=!message
    $('#error').textContent=message||''
  }

  function currentPage() {
    const page=window.location.hash.slice(1)
    return ['estimate','market','analytics','insights'].includes(page)?page:'home'
  }
  function syncMap() {
    const view=state.page==='insights' ? 'insights' : state.page==='analytics' ? (innerWidth<600?'mobile':'desktop') : 'off'
    if (state.mapView!==view) {
      state.mapView=view
      setStateValue('map_view',view)
    }
  }
  function showPage(page) {
    state.page=page
    root.classList.toggle('analytics',page==='analytics'||page==='insights')
    state.mapView ??= data.map_view
    syncMap()
    const market=page==='market'
    $('#home').hidden=page!=='home'
    $('.hero').hidden=page==='home'
    $('#market').hidden=!market
    $('#estimate').hidden=page!=='estimate'
    $('.hero h1').innerHTML=market?'Market <em>insights</em>':'Property price <em>estimator</em>'
    $('#subtitle').textContent=market?'Compare asking prices across '+locations.length+' Gurgaon localities.':'Get a price estimate based on '+markets.all.summary.size.toLocaleString('en-IN')+' local property listings.'
    if(page==='insights'){
      $('.hero h1').innerHTML='Price <em>drivers</em>'
      $('#subtitle').textContent='See how asking prices vary with space, room count and other home features.'
    }
    if(page==='analytics'){
      $('.hero h1').innerHTML='Property <em>analytics</em>'
      $('#subtitle').textContent='Compare asking prices across Gurgaon by locality, built-up area and bedroom count.'
    }
    all('nav button').forEach(b=>{
      b.classList.toggle('active',b.dataset.go===page)
      if (b.dataset.go===page) b.setAttribute('aria-current','page')
      else b.removeAttribute('aria-current')
    })
    if (market) renderMarket()
  }
  function go(page) {
    if (currentPage()!==page) window.location.hash=page
    showPage(page)
    root.scrollIntoView({block:'start'})
  }

  function renderHome() {
    const {summary,groups}=markets.all
    $('#listing-count').textContent=summary.size.toLocaleString('en-IN')
    $('#location-count').textContent=groups.length
    $('#median-price').textContent=money(summary.price)
    $('#median-rate').textContent=rupees(summary.rate)

    const featured=[...groups].sort((a,b)=>b.size-a.size).slice(0,4)
    const max=Math.max(...featured.map(group=>group.price))
    $('#featured').replaceChildren()
    for (const group of featured) {
      const card=document.createElement('button')
      card.innerHTML='<span class="between"><b></b><i>'+icon('arrow')+'</i></span>'+
        '<span>'+group.size+' listings</span><strong>'+money(group.price)+'</strong>'+
        '<div class="bar"><span style="width:'+group.price/max*100+'%"></span></div>'
      card.querySelector('b').textContent=title(group.sector)
      card.onclick=()=>openMarket(group.sector,'all')
      $('#featured').append(card)
    }
  }

  function openMarket(locality='',type='all') {
    $('#search').value=title(locality)
    $('#type-filter').value=type
    $('#sort').value='size'
    go('market')
    $('#localities').scrollTop=0
  }

  function showSavedState() {
    $('#count').textContent=stored.length
    const saved=stored.some(r=>same(r.details,result.details))
    $('#save').setAttribute('aria-pressed',String(saved))
    $('#save').title=saved?'Remove saved estimate':'Save estimate'
    $('#save').setAttribute('aria-label',$('#save').title)
  }
  function store(items) {
    try {
      localStorage.setItem(storageKey,JSON.stringify(items))
      stored=items
      showSavedState()
    } catch {dialog('Storage unavailable','Allow local storage in this browser to save estimates.')}
  }
  function dialog(heading, ...paragraphs) {
    $('#dialog-title').textContent=heading
    const body=$('#dialog-body')
    body.replaceChildren()
    for(const message of paragraphs) {
      const p=document.createElement('p')
      p.textContent=message
      body.append(p)
    }
    if (!modal.open) modal.showModal()
    return body
  }
  function showSaved() {
    const body=dialog('Saved estimates',stored.length?'Saved in this browser. Open an estimate to recalculate it.':'Use the bookmark on a price estimate to save it in this browser.')
    stored.forEach((item,index)=>{
      const d=item.details
      const row=document.createElement('div')
      row.className='saved-row'
      row.innerHTML='<b></b><p></p><div class="between"><button class="link">Open estimate →</button><button class="remove">Remove</button></div>'
      row.querySelector('b').textContent=title(d.sector)+' · '+money(item.price)
      row.querySelector('p').textContent=d.bedRoom+' BHK '+d.property_type+' · '+d.built_up_area+' sq ft · '+d.bathroom+' bath'
      row.querySelector('.link').onclick=()=>{
        modal.close()
        go('estimate')
        fill(d)
        form.requestSubmit()
      }
      row.querySelector('.remove').onclick=()=>{store(stored.filter((_,i)=>i!==index));showSaved()}
      body.append(row)
    })
  }

  function renderEstimate() {
    const {details:d,price,low,high}=result
    $('#amount').innerHTML=money(price).replace(' ',' <small>')+'</small>'
    $('#rate').textContent=rupees(price*1e7/d.built_up_area)+' per sq ft'
    $('#low').textContent=money(low)
    $('#high').textContent=money(high)
    $('.track span').style.left=(price-low)/(high-low)*100+'%'
    $('#snapshot-title').textContent=title(d.sector)+' snapshot'
    const market=markets[d.property_type]
    const local=market.groups.find(g=>g.sector===d.sector)
    const amount=local?.size||0
    $('#sample').textContent=amount?'Based on '+amount+' '+d.property_type+' listing'+(amount===1?'':'s')+' in this locality':'No '+d.property_type+' listings here. The estimate is less reliable.'
    const bars=$('#bars')
    bars.replaceChildren()
    const medianPrice=local?.price
    const values=[['Your estimate',price]]
    if(amount) values.push(['Local median',medianPrice])
    else values.push(['City median',market.summary.price])
    const max=Math.max(...values.map(v=>v[1]))
    for(const [label,value] of values) {
      bars.insertAdjacentHTML('beforeend','<div class="between"><span>'+label+'</span><b>'+money(value)+'</b></div><div class="bar"><span style="width:'+value/max*100+'%"></span></div>')
    }
    showSavedState()
  }

  function renderMarket() {
    const type=$('#type-filter').value
    const summary=markets[type].summary
    $('.metrics').innerHTML='<div>Listings<b>'+summary.size.toLocaleString('en-IN')+'</b></div><div>Median price<b>'+money(summary.price)+'</b></div><div>Median / sq ft<b>'+rupees(summary.rate)+'</b></div>'
    const query=$('#search').value.toLowerCase().trim()
    const sort=$('#sort').value
    const groups=markets[type].groups.filter(g=>g.sector.includes(query))
    groups.sort((a,b)=>sort==='high'?b.price-a.price:sort==='low'?a.price-b.price:b[sort]-a[sort])
    const table=$('#localities')
    table.innerHTML='<div class="table-head table-row"><span>Locality</span><span>Listings</span><span>Median price</span><span>₹ / sq ft</span></div>'
    if(!groups.length)table.textContent='No matching localities. Try another sector or property type.'
    for(const group of groups) {
      const row=document.createElement('button')
      row.className='table-row'
      row.innerHTML='<span></span><span>'+group.size+'</span><span>'+money(group.price)+'</span><span>'+rupees(group.rate)+'</span><i>'+icon('arrow')+'</i>'
      row.firstChild.textContent=title(group.sector)
      row.onclick=()=>{
        sector.value=title(group.sector)
        sector.setCustomValidity('')
        if(type!=='all')form.elements.property_type.value=type
        go('estimate')
        markEdits()
        form.requestSubmit()
      }
      table.append(row)
    }
  }

  function updateCounter(name,value) {
    const field=$('#'+name),choices=options[name]
    const index=choices.indexOf(value)
    field.querySelector('output').textContent=value
    field.firstElementChild.disabled=index===0
    field.lastElementChild.disabled=index===choices.length-1
    field.firstElementChild.onclick=()=>{updateCounter(name,choices[index-1]);markEdits()}
    field.lastElementChild.onclick=()=>{updateCounter(name,choices[index+1]);markEdits()}
  }
  function fill(d) {
    for(const name of Object.keys(counters))updateCounter(name,d[name])
    for(const name of ['property_type','agePossession','floor_category','built_up_area'])form.elements[name].value=d[name]
    for(const name of ['servant room','store room'])form.elements[name].checked=!!d[name]
    sector.value=title(d.sector)
    sector.setCustomValidity('')
    closeList()
    showError(null)
  }
  function details() {
    const d=Object.fromEntries(new FormData(form))
    d.sector=d.sector.trim().toLowerCase()
    d.built_up_area=Number(d.built_up_area)
    for(const name of Object.keys(counters)) {
      const value=$('#'+name+' output').textContent
      d[name]=name==='balcony'?value:Number(value)
    }
    for(const name of ['servant room','store room'])d[name]=d[name]?1:0
    return d
  }
  function markEdits() {
    const changed=!same(details(),result.details)
    $('#result-label').textContent=changed?'Previous estimate':'Estimated price'
    if (submit.disabled) return
    submit.firstChild.textContent=changed?'Update estimate ':'Estimate price '
  }

  function revealEstimate() {
    $('#valuation').animate([{opacity:.65},{opacity:1}],{duration:350})
    if(innerWidth<=850)$('#valuation').scrollIntoView({behavior:'smooth',block:'center'})
  }

  function requestFailed() {
    clearTimeout(state.timer)
    state.pending=false
    submit.disabled=false
    markEdits()
    showError('No response from the estimator. Please try again or refresh the page.')
  }

  // Searchable sector picker with arrow-key navigation.
  function closeList() {
    list.hidden=true
    sector.setAttribute('aria-expanded','false')
    sector.removeAttribute('aria-activedescendant')
  }
  function choose(location) {
    sector.value=title(location)
    sector.setCustomValidity('')
    closeList()
    markEdits()
  }
  let focus=-1
  function highlight(i) {
    focus=i
    Array.from(list.children).forEach((el,index)=>el.setAttribute('aria-selected',String(i===index)))
    if(list.children[i]){
      sector.setAttribute('aria-activedescendant','location-'+i)
      list.children[i].scrollIntoView({block:'nearest'})
    }
  }
  function showList(query) {
    list.hidden=false
    sector.setAttribute('aria-expanded','true')
    list.replaceChildren()
    const matches=locations.filter(v=>v.includes(query))
    matches.forEach((name,i)=>{
      const el=document.createElement('div')
      el.id='location-'+i
      el.setAttribute('role','option')
      el.textContent=title(name)
      el.onmousedown=e=>e.preventDefault()
      el.onclick=()=>choose(name)
      list.append(el)
    })
    if(!matches.length)list.textContent='No matching location'
    highlight(matches.indexOf(sector.value.toLowerCase()))
  }
  sector.onfocus=()=>{sector.select();showList('')}
  sector.onclick=()=>{if(list.hidden)showList('')}
  sector.onblur=()=>{
    const location=sector.value.trim().toLowerCase()
    if(locations.includes(location))choose(location)
    else{sector.setCustomValidity('Choose a location from the list.');closeList()}
  }
  sector.oninput=()=>{sector.setCustomValidity('');showList(sector.value.trim().toLowerCase())}
  sector.onkeydown=e=>{
    if(e.key==='Escape'){closeList();return}
    if(['ArrowDown','ArrowUp'].includes(e.key)){
      e.preventDefault()
      if(list.hidden)showList('')
      const n=list.children.length
      if(n)highlight((focus+(e.key==='ArrowDown'?1:-1)+n)%n)
    }
    if(e.key==='Enter'&&!list.hidden){
      e.preventDefault()
      const el=list.children[Math.max(0,focus)]
      if(el)choose(el.textContent.toLowerCase())
    }
  }
  if(!$('#bedRoom')) {
    for(const [key,label] of Object.entries(counters)){
      $('#counters').insertAdjacentHTML('beforeend','<div class="field"><span>'+label+'</span><div class="control step" id="'+key+'"><button type="button" aria-label="Decrease '+label+'"><i data-icon="minus"></i></button><output aria-label="'+label+'"></output><button type="button" aria-label="Increase '+label+'"><i data-icon="plus"></i></button></div></div>')
    }
    all('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon))
    options.agePossession.forEach(a=>$('#age').add(new Option(a,a)))
    options.floor_category.forEach((f,i)=>$('#floor').add(new Option(['Low (0–3)','Mid (4–8)','High (9+)'][i],f)))
    $('#area').min=options.built_up_area.min
    $('#area').max=options.built_up_area.max
    fill(data.error?state.details:result.details)
  } else {
    const current=details()
    for(const key of Object.keys(counters))updateCounter(key,current[key])
  }
  form.oninput=()=>{showError(null);markEdits()}
  form.onsubmit=e=>{
    e.preventDefault()
    if(state.pending)return
    const d=details()
    if(!locations.includes(d.sector)){showError('Choose a valid sector or locality.');sector.focus();return}
    showError(null)
    // An unchanged Streamlit response may not trigger another render.
    if(same(d,result.details)){
      markEdits()
      revealEstimate()
      return
    }
    state.details=d
    state.pending=true
    submit.disabled=true
    submit.firstChild.textContent='Estimating… '
    state.timer=setTimeout(requestFailed,10000)
    try {
      setTriggerValue('request',d)
    } catch {
      requestFailed()
    }
  }
  $('#reset').onclick=()=>{fill(example);form.requestSubmit()}
  $('#save').onclick=()=>store(stored.some(r=>same(r.details,result.details))?stored.filter(r=>!same(r.details,result.details)):[result,...stored])
  $('#saved').onclick=showSaved
  $('#close').onclick=()=>modal.close()
  modal.onclick=e=>{const box=modal.getBoundingClientRect()
    if(e.target===modal && (e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom))modal.close()}
  $('#about').onclick=$('#range-info').onclick=()=>dialog('How the estimate works',
    'A model trained on 3,325 Gurgaon listings uses your location, built-up area, room counts, floor and property age to estimate an asking price.',
    'The range uses the middle 80% of actual-to-predicted price ratios from grouped validation, separately for flats and houses. It describes past errors and cannot guarantee a sale price.',
    'The median absolute error was about ₹24 lakh for flats and ₹75 lakh for houses. The listings are a historical sample. Prices may have changed.')
  all('[data-go]').forEach(b=>b.onclick=()=>b.dataset.go==='market'?openMarket():go(b.dataset.go))
  $('#explore').onclick=()=>openMarket(result.details.sector,result.details.property_type)
  $('#search').oninput=renderMarket
  $('#sort').onchange=$('#type-filter').onchange=renderMarket
  renderHome()
  showPage(currentPage())
  renderEstimate()
  showError(data.error)
  clearTimeout(state.timer)
  submit.disabled=false
  markEdits()
  if(state.pending&&!data.error&&state.page==='estimate')revealEstimate()
  state.pending=false
  function onNavigation() {
    if(currentPage()!==state.page) {
      showPage(currentPage())
      root.scrollIntoView({block:'start'})
    }
  }
  window.addEventListener('hashchange',onNavigation)
  window.addEventListener('resize',syncMap)
  return ()=>{
    window.removeEventListener('hashchange',onNavigation)
    window.removeEventListener('resize',syncMap)
  }
}
