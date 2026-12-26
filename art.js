// Original vector mascots for the five boxes.
const ink='#201934', milk='#fff7df', gold='#ffcf42', coral='#ff624a', mint='#62e0bc', pink='#ff96c1', lilac='#b89aff'
const palette=[gold,pink,mint,lilac,'#ff9163']
const svg=(body,view='0 0 240 200')=>`<svg viewBox="${view}" aria-hidden="true" stroke="${ink}" fill="none" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round">${body}</svg>`
function spark(x,y,size,fill=milk){
  return `<path transform="translate(${x} ${y}) scale(${size})" fill="${fill}" stroke="none" d="M0-18Q2-2 14 0Q2 2 0 18Q-2 2-14 0Q-2-2 0-18"/>`
}
function face(x,y,scale=1){
  return `<g transform="translate(${x} ${y}) scale(${scale})"><g fill="${ink}" stroke="none"><ellipse cx="-13" cy="-4" rx="4" ry="9"/><ellipse cx="13" cy="-4" rx="4" ry="9"/></g><path d="M-17 10Q0 31 17 10"/></g>`
}
const logo = svg(`<g transform="rotate(-7 32 34)"><path d="M30 20L19 6M33 17L46 4" stroke="${gold}"/><rect x="3" y="15" width="58" height="42" rx="11" fill="${gold}" stroke="none"/><rect x="9" y="21" width="37" height="30" rx="7" fill="${milk}" stroke-width="3.6"/>${face(27,34,.54)}<path d="M53 27v1m0 9v1" stroke-width="5"/></g>`,'0 0 64 64')
const icons={
 full:'M9 3H3v6m12-6h6v6M3 15v6h6m12-6v6h-6',
 share:'M12 15V2m-5 5 5-5 5 5M5 11H3v10h18V11h-2',
 back:'M20 12H4m7-7-7 7 7 7', arrow:'M4 12h16m-7-7 7 7-7 7',
 close:'M5 5l14 14M5 19 19 5', check:'M4 12l5 5L20 6',
 crown:'M3 6l5 5 4-8 4 8 5-5-2 13H5Z',
 help:'M9 9a3 3 0 1 1 4 2.83Q12 12 12 14m0 3v.1M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0',
}
const icon=name=>`<svg viewBox="0 0 24 24" class="icon" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round" fill="none" aria-hidden="true"><path d="${icons[name]}"/></svg>`
const pictures={
 buzz:svg(`
 <path d="M16 100L46 95 25 72 70 77 62 19 107 56 137 12 146 61 202 26 184 84 229 91 184 114 201 159 157 144 110 191 87 150 30 169 48 125Z" fill="${milk}" stroke="none"/>
 <g transform="rotate(-12 122 110)">
 <ellipse cx="120" cy="154" rx="82" ry="22" fill="${ink}"/>
 <path d="M39 120v23c0 42 162 42 162 0v-23" fill="${lilac}"/>
 <ellipse cx="120" cy="120" rx="81" ry="29" fill="${milk}"/>
 <path fill="${coral}" d="M57 113Q57 49 120 49T183 113C183 144 57 144 57 113Z"/>
 <path d="M70 91Q76 71 96 66" stroke="${milk}" stroke-width="8"/>
 <path d="M101 84l13 8-15 5m46-13-13 8 15 5"/>
 <path d="M107 105q13 5 27 0q-1 24-17 17q-8-3-10-17" fill="${ink}"/>
 <path d="M115 118q6-7 14-1" stroke="${pink}" stroke-width="4"/>
 <path d="M58 144v10m10-7v10m10-8v9"/>
 </g>
 <path d="M22 22l34 19-17 6 19 18-40-16 16-8Z" fill="${ink}" stroke-width="2"/>
 <path d="M169 57l12-35 9 11 23-15-24 30-5-10Z" fill="${ink}" stroke-width="2"/>
 ${spark(214,72,.7,ink)}${spark(27,130,.8,ink)}`),
 bluff:svg(`
 <path fill="${milk}" d="M65 60l75-38 52 25 15 110-115 21Z" transform="rotate(7 130 100)"/>
 <path d="M146 20l9 39 43-5M162 78l21-3M164 91l20-2M165 104l17-1" stroke-width="3.6"/>
 <g transform="rotate(-10 110 107)">
 <path d="M89 25h46v15h-8v46l49 68q13 24-12 24H51q-30 0-10-28l55-64V40h-7Z" fill="${milk}"/>
 <path d="M77 109Q90 96 111 109T148 116L176 155Q188 178 164 178H51Q21 178 42 149Z" fill="${mint}"/>
 <path d="M97 40h29M106 53h-8m8 12h-8m8 12h-8" stroke-width="3"/>
 <path d="M74 120h71l-6 20q-22 7-27-12h-6q-6 19-26 12Z" fill="${ink}"/>
 <path d="M85 131l5-5m34 6 6-6" stroke="${milk}" stroke-width="3"/>
 <path d="M98 151q19 14 31-3"/>
 </g>
 <g fill="${mint}"><circle cx="52" cy="57" r="12"/><circle cx="72" cy="19" r="7"/><circle cx="30" cy="91" r="6"/></g>
 <path d="M185 147l10 11 22-25" stroke="${ink}" stroke-width="8"/>
 ${spark(202,25,.75,ink)}${spark(31,134,.85)}`),
 scale:svg(`
 <g transform="rotate(-16 120 106)">
 <circle cx="120" cy="106" r="76" fill="${lilac}"/>
 <path d="M57 65q24-30 48-29c20 20-10 16-3 32s-20 8-18 22-14 18-35 0zm96-26q39 20 42 65-28 16-35-7t-18-28q-13-7 11-30M69 162Q92 129 115 154t53 10q-52 37-99-2" fill="${milk}" stroke-width="3"/>
 ${face(116,95,1.2)}
 <path d="M45 97C-61 154 300 150 196 95M44 95C-79 169 321 172 196 96L196 80C277 110-28 110 45 80Z" fill="${gold}" transform="translate(0 17)"/>
 <path d="M55 123l-2 9m21-6-1 15m20-13v8m21-7v15m21-15v8m20-9 1 14m19-17 1 8m18-12 3 14" stroke-width="3"/>
 </g>
 ${spark(35,49,.9,ink)}${spark(207,137,1)}${spark(182,21,.57,ink)}
 <path d="M17 91l14-12m-1 22 10-9m159 75 12-13" stroke-width="3"/>`),
 clue:svg(`
 <path d="M146 148C221 196 228 95 195 119s-12 76 30 52" stroke-width="6"/>
 <g transform="rotate(-32 115 104)">
 <path d="M81 97L94 188Q112 198 132 188L148 94Z" fill="${mint}"/>
 <path d="M110 154v15" stroke-width="11"/><path d="M110 153v2" stroke-width="5" stroke="${milk}"/>
 <circle cx="114" cy="76" r="58" fill="${coral}"/>
 <path d="M65 52q15-31 58-33M63 68q30-41 76-41M71 83q35-47 81-48M84 91q36-43 80-39M95 103q26-36 73-36M109 113q28-32 58-30" stroke-width="3.2"/>
 <rect x="51" y="71" width="126" height="16" rx="8" fill="${gold}"/>
 <path d="M70 49q7-21 35-24" stroke="${milk}" stroke-width="6"/>
 <g fill="${milk}"><ellipse cx="99" cy="75" rx="16" ry="23"/><ellipse cx="130" cy="75" rx="16" ry="23"/></g>
 <g fill="${ink}"><ellipse cx="105" cy="79" rx="4" ry="9"/><ellipse cx="136" cy="79" rx="4" ry="9"/><ellipse cx="117" cy="113" rx="11" ry="14"/></g>
 </g>
 <path d="M157 41l12-24m2 40 26-15m-21 35 25-2" stroke-width="6"/>
 ${spark(32,127,1)}${spark(56,168,.7,ink)}${spark(216,98,.7)}`),
 friend:svg(`
 <path d="M37 167L22 188l40-9h44c46 0 80-86 13-108S-3 111 37 167Z" fill="${gold}"/>
 ${face(72,125,1.22)}
 <path d="M176 139l35 19-7-36c45-57-11-117-72-93-49 20-45 93 10 107q16 6 34 3Z" fill="${pink}"/>
 <path d="M159 111C69 60 148 36 159 69c22-35 77 1 0 42Z" fill="${coral}"/>
 <path d="M132 70q2-6 9-6" stroke="${milk}" stroke-width="5"/>
 <path d="M52 58l-9-15m26 9 1-25m13 23 8-12"/>
 ${spark(173,169,1)}${spark(214,32,.77,ink)}${spark(21,75,.58)}
 `),
}
