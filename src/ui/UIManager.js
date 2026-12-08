import { CONTROL_HINTS } from '../input/controls.js';
import { GAME_CONFIG } from '../game-config.js';
import { getMotifDefinition } from '../audio/level-motifs.js';
import { Orca } from '../player/index.js';
import { BOSS_DEFS } from '../enemies/bosses.js';
import { LEVEL_INTRODUCTIONS } from '../worlds/level-introductions.js';
import { SPECIES_CATALOG, getJournalRealmProgress } from '../progression/species.js';
import { TIDE_TRIAL_TIERS, generateDailyTideTrials, generateTideTrialFromShareCode } from '../worlds/TideTrials.js';

export function formatSonarCaption(event = {}, player = {}) {
  const dx = Number(event.x) - Number(event.originX ?? player.x ?? 0);
  const dy = Number(event.y) - Number(event.originY ?? player.y ?? 0);
  const range = Number.isFinite(event.range) && event.range > 0 ? event.range : 680;
  const horizontal = Math.abs(dx) < 24 ? 'ahead' : dx < 0 ? 'left' : 'right';
  const vertical = Math.abs(dy) < 36 ? '' : dy < 0 ? 'above' : 'below';
  const distance = Math.hypot(dx, dy) <= range * 0.42 ? 'close' : 'far';
  return `Echo: ${[vertical, horizontal, distance].filter(Boolean).join(', ')}`;
}

const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const COLOUR_HEX = { classic:'#101820', midnight:'#142d50', teal:'#075b62', rose:'#553448', gold:'#56451b' };

const BADGE_PALETTES = [
  ['#ffb06e','#713b45'], ['#62e3cf','#12546a'], ['#b5a2ff','#3e3977'],
  ['#9fe7d2','#245e57'], ['#d4f1ff','#315f86'], ['#6be8df','#123f60'],
  ['#d9f4ff','#456d91']
];
const BADGE_MARKS = [
  '<path d="M25 42c8-13 22-13 30 0M25 51c8-13 22-13 30 0"/>',
  '<path d="M40 58V28m0 12c-12 0-17-8-17-17 12 0 17 6 17 17Zm0-8c0-12 6-18 17-18 0 12-5 18-17 18Z"/>',
  '<path d="M40 59V20m-14 8 14 12 14-12M28 52l12-10 12 10"/>',
  '<path d="m40 17 15 18-15 25-15-25 15-18Zm0 0v43m-15-25h30"/>',
  '<path d="M21 39c12-17 27-17 39 0-12 17-27 17-39 0Zm19-7 9 7-9 7Z"/>',
  '<path d="M40 17c15 0 23 14 16 26-5 9-17 12-25 5-7-6-5-17 3-20 7-3 13 3 10 9"/>',
  '<path d="M24 25h32v30H24zM31 19v12m18-12v12M31 43l9 8 9-8"/>'
];
function badgeArtwork(index, earned) {
  const [accent, shadow] = BADGE_PALETTES[Math.floor(index / 3)] ?? BADGE_PALETTES[0];
  return `<svg class="badge-emblem" viewBox="0 0 80 80" aria-hidden="true"><defs><linearGradient id="badge-metal-${index}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff8d8"/><stop offset=".42" stop-color="${accent}"/><stop offset="1" stop-color="${shadow}"/></linearGradient></defs><path class="badge-ribbon" d="M25 55 20 73l20-9 20 9-5-18" fill="${shadow}" stroke="#f4e5bb" stroke-width="2"/><path d="M40 5 66 16 70 42 57 65 40 73 23 65 10 42 14 16Z" fill="url(#badge-metal-${index})" stroke="#fff1c4" stroke-width="3"/><path d="M40 12 60 21 63 41 52 59 40 65 28 59 17 41 20 21Z" fill="none" stroke="#fff" stroke-opacity=".62" stroke-width="1.5"/><g fill="none" stroke="${earned?'#fff9d8':'#d7e4eb'}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" opacity="${earned?1:.7}">${BADGE_MARKS[index%7]}</g><circle cx="40" cy="40" r="29" fill="none" stroke="${shadow}" stroke-opacity=".55" stroke-width="1.5"/><path d="m15 17 4-5m42 5 4-5" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg>`;
}
const VICTORY_BY_LEVEL = ['tail slap','barrel roll','leap/splash','treasure chest spin','bubble-ring trick','tail flip','spiral swim','somersault','big tail splash','kelp weave','spinning dash','jump through bubbles','ice arch slide','double flip','grand victory leap'];

/** DOM-only UI adapter. It owns presentation and input forwarding, never gameplay simulation. */
const HUD_WORLD_GLYPHS=['✿','❧','❄','⌘','◉','✧','ᚱ'];

export class UIManager {
  constructor({ root, runtime, onStartLevel = null, onStartBonusLevel = null, onStartFinalLevel = null, onStartTideTrial = null, onMainMenu = null, onInput = null } = {}) {
    if (!root || typeof root.replaceChildren !== 'function') throw new TypeError('UIManager requires a DOM root element');
    if (!runtime) throw new TypeError('UIManager requires the composed game runtime');
    this.root = root; this.runtime = runtime; this.onStartLevel = onStartLevel; this.onStartBonusLevel=onStartBonusLevel; this.onStartFinalLevel=onStartFinalLevel; this.onStartTideTrial=onStartTideTrial; this.onMainMenu = onMainMenu; this.onInput = onInput;
    this.input = { left:false, right:false, jump:false, shoot:false, callWhistle:false, callPulse:false, callContact:false, dropThrough:false }; this.showLevelIntroductions = runtime.state.settings?.showLevelIntroductions !== false; this.pendingLevel = null; this.characterType = runtime.player.characterType ?? 'orca';
    this._activePointers = new Map();
    this.screen = 'menu'; this._click = e => this.#handleClick(e); this._change = e => this.#handleChange(e); this._pointerDown = e => this.#handlePointer(e, true); this._pointerUp = e => this.#handlePointer(e, false);
    root.addEventListener('click', this._click); root.addEventListener('change', this._change);
    root.addEventListener('pointerdown', this._pointerDown); root.addEventListener('pointerup', this._pointerUp); root.addEventListener('pointercancel', this._pointerUp); root.addEventListener('lostpointercapture', this._pointerUp);
    this.#installStyles();
  }

  #installStyles() {
    if (typeof document === 'undefined' || document.getElementById('orca-ui-styles') || document.querySelector('style[data-orca-inline-styles]')) return;
    const link = document.createElement('link'); link.id = 'orca-ui-styles'; link.rel = 'stylesheet'; link.href = new URL('./ui.css', import.meta.url).href; document.head.append(link);
  }
  #shell(title, body, subtitle='') {
    this.#stopPreview();
    this.screen = title.toLowerCase().replace(/[^a-z]+/g,'-');
    this.root.innerHTML = `<section class="orca-ui"><header class="orca-top"><div class="orca-mark">◈ ORCA ADVENTURE</div><div class="orca-sub">${esc(subtitle)}</div></header><main class="orca-panel"><h1 tabindex="-1" aria-live="polite">${esc(title)}</h1>${body}</main><footer class="orca-foot">THE DEEP IS CALLING <span>◆ ◆ ◆</span></footer></section>`;
    this.root.querySelector('.orca-panel h1')?.focus?.({ preventScroll: true });
    return this.root;
  }
  #button(label, action, extra='') { return `<button type="button" class="orca-btn ${extra}" data-action="${esc(action)}">${esc(label)}</button>`; }
  #state() { return this.runtime.progression.getProgressionState(); }
  #isCoop() { return (this.runtime.playerCount ?? 1) === 2; }
  #controlsHint() {
    return this.#isCoop()
      ? CONTROL_HINTS.players.map(line => `<p class="orca-hint">${esc(line)}</p>`).join('')
      : `<p class="orca-hint">Keyboard: ${esc(CONTROL_HINTS.solo)}</p>`;
  }
  /** Player 2's look, chosen on the main menu next to the players toggle. */
  #coopPanel() {
    const second = this.runtime.player2;
    if (!this.#isCoop() || !second) return '';
    const characters = GAME_CONFIG.playableCharacters.map(ch => `<option value="${esc(ch.id)}" ${ch.id === second.characterType ? 'selected' : ''}>${esc(ch.name)}</option>`).join('');
    const colours = GAME_CONFIG.playerColours.map(c => `<option value="${esc(c)}" ${c === second.color ? 'selected' : ''}>${esc(c[0].toUpperCase() + c.slice(1))}</option>`).join('');
    return `<div class="orca-coop"><strong>PLAYER 2</strong><label>Character<select data-p2="characterType">${characters}</select></label><label>Colour<select data-p2="colour">${colours}</select></label><small>Lives and score are shared. Each player keeps their own power-ups.</small></div>`;
  }
  #handleCoopChange(e) {
    const field = e.target?.dataset?.p2;
    if (!field) return false;
    this.runtime.player2?.customize?.(field === 'colour' ? { color: e.target.value } : { characterType: e.target.value });
    return true;
  }
  showMainMenu() {
    const players = this.#isCoop() ? 'Players: 2 (co-op)' : 'Players: 1';
    return this.#shell('Orca Adventure', `<p class="orca-lead">A pixel-deep journey across seven underwater and mythic worlds.</p><div class="orca-actions">${this.#button('Start Adventure','setup','primary')}${this.#button('Tide Trials · Daily Puzzles','tide-trials')}${this.#button(players,'players')}${this.#button('World Map','map')}${this.#button('Load Save','load')}${this.#button('Save Game','save')}${this.#button('Settings','settings')}${this.#button('Controls','controls')}</div>${this.#coopPanel()}${this.#controlsHint()}`,'MAIN MENU');
  }
  showTideTrials() {
    try { this.dailyTideTrials = generateDailyTideTrials(); }
    catch (error) {
      this.dailyTideTrials = null;
      const body = '<p class=orca-lead>A safe, solver-proven daily challenge could not be composed.</p><p class=orca-hint>' + esc(error.message) + '</p><div class=orca-actions>' + this.#button('Try Again', 'tide-trials', 'primary') + this.#button('Main Menu', 'menu') + '</div>';
      return this.#shell('Tide Trials Unavailable', body, 'DAILY GENERATION');
    }
    const date = this.dailyTideTrials.easy.date;
    const descriptions = {
      easy: 'A short switch-and-gate challenge.',
      medium: 'Activate the resonators in the right order.',
      hard: 'Push one echo core through two persistent cradles, then wake the echo switch.'
    };
    const cards = TIDE_TRIAL_TIERS.map(tier => {
      const trial = this.dailyTideTrials[tier];
      const label = tier.toUpperCase();
      const button = this.#button('Dive · ' + label, 'tide-tier')
        .replace('data-action="tide-tier"', 'data-action="tide-tier" data-tier="' + tier + '"');
      return '<article class="tide-trial-card" style="--tide-accent:' + esc(trial.realm.accent) + '"><p class="atlas-kicker">' + label + ' · ' + esc(trial.realm.name) +
        '</p><h2>' + esc(trial.title) + '</h2><p>' + descriptions[tier] +
        '</p><p class="orca-hint">Proven route: ' + trial.solution.length +
        ' actions</p><p class="tide-trial-code"><strong>SHARE CODE</strong> <code>' +
        esc(trial.shareCode) + '</code></p>' + button + '</article>';
    }).join('');
    const body = '<p class="orca-lead">A fresh set of offline-generated puzzles every UTC day. Each challenge is checked by the puzzle runtime before it is offered.</p>' +
      '<p class="atlas-kicker">DAILY SEED · ' + esc(date) + ' UTC</p>' +
      '<div class="tide-trial-grid">' + cards + '</div>' +
      '<form class="orca-form" data-form="tide-share"><label>Play a shared challenge<input name="shareCode" maxlength="24" autocomplete="off" placeholder="TT1-SEED-H" required></label>' +
      '<p class="orca-hint" data-tide-share-message aria-live=polite>Enter a Tide Trials share code to recreate the same puzzle.</p>' +
      '<div class="orca-actions">' + this.#button('Load Share Code', 'tide-share', 'primary') +
      this.#button('Main Menu', 'menu') + '</div></form>' +
      '<p class="orca-hint">The date is read in UTC. Easy, Medium and Hard use different puzzle templates; the share code stores the seed and tier, not a server link.</p>';
    return this.#shell('Tide Trials', body, 'DAILY CHALLENGE · THREE DIFFICULTIES');
  }
  showTideTrialVictory({ tier = 'easy', shareCode = '', realm = '', playerName = this.runtime.player.name } = {}) {
    const body = '<p class="orca-lead">' + esc(playerName) + ' solved the ' + esc(tier) +
      ' Tide Trial in ' + esc(realm) + '.</p><p class="tide-trial-code"><strong>SHARE THIS CHALLENGE</strong><code>' +
      esc(shareCode) + '</code></p><p class="orca-hint">Anyone with this code can recreate the same seed and difficulty offline.</p>' +
      '<div class="orca-actions">' + this.#button('Another Daily Trial', 'tide-trials', 'primary') +
      this.#button('Main Menu', 'menu') + '</div>';
    return this.#shell('Tide Trial Complete', body, 'TIDE TRIALS · COMPLETE');
  }
  showCharacterSetup({ name = this.runtime.player.name, colour = this.runtime.player.color, difficulty = this.#state().difficulty, characterType = this.runtime.player.characterType ?? 'orca' } = {}) {
    const colors = GAME_CONFIG.playerColours.map(c => `<option value="${c}" ${c===colour?'selected':''}>${c[0].toUpperCase()+c.slice(1)}</option>`).join('');
    const characters = GAME_CONFIG.playableCharacters.map(ch => `<option value="${ch.id}" ${ch.id===characterType?'selected':''}>${esc(ch.name)} — ${esc(ch.description)}</option>`).join('');
    const selectedCharacter = GAME_CONFIG.playableCharacters.find(ch => ch.id === characterType) ?? GAME_CONFIG.playableCharacters[0];
    const result = this.#shell('Choose Your Character', `<div class="orca-setup"><div class="orca-preview"><canvas data-preview width="240" height="150" aria-label="Selected character animated preview"></canvas><strong data-character-caption>${esc(selectedCharacter.name.toUpperCase())} · ${esc(selectedCharacter.description.toUpperCase())}</strong><section class="character-backstory" aria-live="polite"><h2>THEIR STORY</h2><p data-character-backstory>${esc(selectedCharacter.backstory)}</p></section></div><form data-form="setup" class="orca-form"><label>Character<select name="characterType">${characters}</select></label><label>Player name<input name="name" maxlength="24" required value="${esc(name)}"></label><label>Colour / Accent<select name="colour">${colors}</select></label><label>Difficulty<select name="difficulty"><option value="easy" ${difficulty==='easy'?'selected':''}>Easy</option><option value="hard" ${difficulty==='hard'?'selected':''}>Hard</option></select></label><div class="orca-actions">${this.#button('Continue','begin','primary')}${this.#button('Back','menu')}</div></form></div>`,'CHARACTER SELECTION');
    this.characterType=characterType;
    this.#drawPreview(result.querySelector('[data-preview]'), colour, characterType);
    return result;
  }
  #stopPreview(){if(this._previewFrame!==undefined&&typeof cancelAnimationFrame==='function')cancelAnimationFrame(this._previewFrame);this._previewFrame=undefined;this._previewPlayer=null;}
  #drawPreview(canvas, colour='classic', characterType=this.characterType??'orca') {
    if(!canvas)return;
    this.#stopPreview();
    const ctx=canvas.getContext('2d');
    const preview=new Orca({x:87,y:55,name:'Preview',color:colour,characterType});
    preview.animationState='idle';
    this._previewPlayer=preview;
    const paintBackground=()=>{
      ctx.clearRect(0,0,canvas.width,canvas.height);
      ctx.fillStyle='#0a5970';ctx.fillRect(0,0,canvas.width,canvas.height);
      for(let i=0;i<8;i++){ctx.fillStyle='rgba(180,245,255,.22)';ctx.fillRect((i*37+13)%230,(i*23+8)%140,3,3);}
    };
    const draw=()=>{
      paintBackground();
      preview.x=87;preview.y=55;preview.vx=0;preview.vy=0;preview.facing=1;
      preview.render(ctx,0);
    };
    draw();
    if(typeof requestAnimationFrame==='function'){
      const animate=()=>{
        if(!this._previewPlayer||this._previewPlayer!==preview)return;
        preview.animation.update(1/60);draw();
        this._previewFrame=requestAnimationFrame(animate);
      };
      this._previewFrame=requestAnimationFrame(animate);
    }
  }
  showWorldMap() {
    const p=this.#state(), completed=p.completedLevels??{}, unlocked=new Set(p.unlockedLevels??[1]), gold=new Set(p.goldLevels??[]);
    const worlds=GAME_CONFIG.worlds, coords=[], bands=[]; let nodes='', totalDone=0, totalGold=0;
    const worldGlyphs=['✿','❧','❄','⌘','◉','✧','ᚱ'];
    const worldTones=[['#ffb56b','#713e4b'],['#72e6c8','#145b62'],['#b8a5ff','#433c7b'],['#9be7d4','#245d58'],['#d5f1ff','#315f86'],['#6be8df','#123f60'],['#e3d3a2','#62533e']];
    worlds.forEach((world,wi)=>{
      const y=38+wi*67, regionTop=wi*(100/worlds.length), [accent,shadow]=worldTones[wi]??worldTones[0];
      bands.push(`<div class="atlas-band" style="top:${regionTop}%;--world-accent:${accent};--world-shadow:${shadow}"><span class="atlas-band-glow"></span></div>`);
      nodes+=`<div class="atlas-world-tag" style="top:${y/490*100}%;--world-accent:${accent};--world-shadow:${shadow}"><i>${worldGlyphs[wi]??'✦'}</i><span><small>WORLD 0${wi+1}</small><b>${esc(world.name)}</b></span></div>`;
      world.levels.forEach((level,li)=>{
        const x=145+li*112, point={x,y}; coords[level-1]=point;
        const done=completed[level]??completed[String(level)]??{}, isGold=gold.has(level)||!!done.hard, isGreen=!!done.easy;
        const status=isGold?'gold':isGreen?'green':unlocked.has(level)?'available':'locked';
        if(isGold||isGreen)totalDone++; if(isGold)totalGold++;
        nodes+=`<button type="button" class="map-node ${status}" style="left:${x/510*100}%;top:${y/490*100}%" data-action="level" data-level="${level}" ${status==='locked'?'disabled':''} aria-label="${esc(world.name)}, level ${level}, ${status}" title="${esc(world.name)} · Level ${level} · ${status}"><b>${String(level).padStart(2,'0')}</b><small>${status==='gold'?'GOLD':status==='green'?'CLEAR':status==='available'?'DIVE':'LOCKED'}</small></button>`;
      });
      const bossLevel=world.levels[2],point=coords[bossLevel-1],bossId=world.bossId,bossOpen=(p.unlockedBosses??[]).includes(bossId),bossDone=(p.defeatedBosses??[]).includes(bossId);
      const guardianName=BOSS_DEFS[bossId]?.name ?? bossId;
      nodes+=`<div class="boss-marker-wrap ${bossDone?'is-defeated':bossOpen?'is-open':'is-locked'}" style="left:94%;top:${point.y/490*100}%" title="${esc(guardianName)}" role="img" aria-label="${esc(guardianName)}, guardian ${bossDone?'defeated':bossOpen?'unlocked':'locked'}"><span class="map-boss ${bossDone?'defeated':bossOpen?'open':'locked'}">${bossDone?'✦':'♛'}</span><small>${bossDone?'FALLEN':bossOpen?'AWAKENED':'GUARDIAN'}</small></div>`;
    });
    const allCoords=worlds.flatMap(w=>w.levels.map(level=>coords[level-1]));
    const route=allCoords.map((point,i)=>i?`L ${point.x} ${point.y}`:`M ${point.x} ${point.y}`).join(' ');
    const legend=`<div class="map-legend"><span><i class="gold"></i> Gold clear</span><span><i class="green"></i> Level cleared</span><span><i class="available"></i> Ready to dive</span><span><i class="locked"></i> Uncharted</span><span><i class="boss-key">♛</i> Guardian</span></div>`;
    const cheat=p.orcalordUnlocked?`<p class="orca-cheat">ORCALORD ACCESS UNLOCKED</p>`:'';
    const badgeSet=new Set(this.runtime.profile?.badges??[]),bonusOpen=Array.from({length:GAME_CONFIG.progression.totalLevels},(_,i)=>i+1).every(n=>badgeSet.has(n));
    const bonusEntry=bonusOpen?this.#button('✦ Enter The Seven Echoes','bonus-campaign','primary'):`<p class="orca-hint">SECRET BONUS CAMPAIGN · ${badgeSet.size}/21 badges collected</p>`;
    const totalLevels=GAME_CONFIG.progression.totalLevels,totalBosses=worlds.filter(world=>world.bossId).length,progress=Math.round(totalDone/totalLevels*100);
    return this.#shell('Expedition Atlas',`<div class="map-intro"><div><p class="atlas-kicker">THE SEVEN REALMS · FIELD CHART 07</p><p class="orca-lead">Follow the current through forgotten waters and mythic lands. Clear each trail, claim its relic, and challenge the guardian.</p></div><div class="map-progress"><div><b>${totalDone}<small>/${totalLevels}</small></b><small>DISCOVERED</small></div><div><b>${totalGold}</b><small>GOLD RELICS</small></div><div><b>${totalBosses}</b><small>GUARDIANS</small></div><div class="map-progress-bar"><i style="--progress:${progress}%"></i></div></div></div><div class="orca-map map-atlas map-atlas-v2"><div class="map-grid" aria-hidden="true"></div>${bands.join('')}<svg viewBox="0 0 510 490" preserveAspectRatio="none" aria-hidden="true"><path class="map-route-shadow" d="${route}"/><path class="map-route" d="${route}"/></svg>${nodes}<div class="map-compass" aria-hidden="true">N<br>✧</div><div class="map-depth" aria-hidden="true">NORTH → THE UNKNOWN</div><div class="atlas-seal" aria-hidden="true">✦<small>ORCA<br>EXPEDITION</small></div></div>${legend}${cheat}<div class="orca-actions">${this.#button('Expedition Journal','journal')}${bonusEntry}${this.#button('Return to Main Menu','menu')}</div>`,`EXPEDITION ATLAS · ${totalLevels} LEVELS · ${totalBosses} GUARDIANS`);
  }
  showJournal() {
    const discovered = new Set(this.runtime.profile?.journalSpecies ?? []);
    const entries = SPECIES_CATALOG;
    const progress = getJournalRealmProgress([...discovered]);
    const sections = progress.map(realmProgress => {
      const { realm, found, total, complete, percent, name: rewardName, mark: rewardMark } = realmProgress;
      const cards = entries.filter(species => species.realm === realm).map((species, index) => {
        const logged = discovered.has(species.id);
        const mark = logged ? (species.kind === 'guardian' ? '♛' : ['◉','✦','≈','❖'][index % 4]) : '◈';
        const source = logged && species.source
          ? `<a class="journal-source" href="${esc(species.source)}" target="_blank" rel="noopener noreferrer">Field note source</a>`
          : '';
        return `<article class="badge-card journal-card ${logged ? 'earned' : 'locked'}"><div class="badge-art"><span aria-hidden="true">${mark}</span><small>${logged ? (species.kind === 'guardian' ? 'GUARDIAN' : 'LOGGED') : 'UNKNOWN'}</small></div><b>${logged ? esc(species.name) : 'Unknown creature'}</b><small>${esc(realm)} · ${species.kind === 'guardian' ? 'Guardian' : 'Creature'}</small><p>${logged ? esc(species.fact) : 'Pulse sonar near this creature or guardian during its encounter to record a field note.'}</p>${source}<strong>${logged ? '✦ FIELD NOTE RECORDED' : '◈ NOT YET DISCOVERED'}</strong></article>`;
      }).join('');
      const reward = complete
        ? `<div class="journal-reward unlocked" aria-label="Pod marking unlocked: ${esc(rewardName)}"><span aria-hidden="true">${rewardMark}</span><b>${esc(rewardName)}</b><small>POD MARKING UNLOCKED</small></div>`
        : `<div class="journal-reward locked"><span aria-hidden="true">◇</span><b>${esc(rewardName)}</b><small>DISCOVER ALL ${total} ENTRIES</small></div>`;
      return `<section class="journal-realm"><div class="journal-realm-heading"><h2>${esc(realm)}</h2><span>${found}/${total} · ${percent}%</span></div><div class="journal-realm-progress"><div class="journal-progress-track" role="progressbar" aria-label="${esc(realm)} journal completion" aria-valuemin="0" aria-valuemax="${total}" aria-valuenow="${found}"><i style="width:${percent}%"></i></div>${reward}</div><div class="badge-grid">${cards}</div></section>`;
    }).join('');
    return this.#shell('Expedition Journal', `<p class="orca-lead">Field notes · ${discovered.size}/${entries.length} discoveries recorded. Complete a realm to earn its pod marking. Realm names are adventure groupings; real species may naturally live in different habitats.</p>${sections}<div class="orca-actions">${this.#button('Back to Expedition Atlas','map')}</div>`, 'FIELD NOTES · SEVEN REALMS');
  }
  showSpeciesLogged({ species } = {}) {
    const node = this.root.querySelector('[data-journal-notice]');
    if (!node || !species?.name) return false;
    node.textContent = `Species logged: ${species.name}`; node.hidden = false;
    return true;
  }
  showBonusCampaign() {
    const names=['Coral Warden — Crown of Tides','Ruin Colossus — Echo Titan','Abyss Emperor — Void Crown','Kelp Guardian — Thorn Sovereign','Ice Leviathan — Whiteout','Hadal Sovereign — Pressure King','Frost Jötunn — Ragnarök'];
    const cleared=new Set(this.#state().completedBonusLevels??[]);
    const cards=names.map((name,i)=>`<article class="bonus-stage"><small>DOMAIN ECHO · STAGE ${i+1}</small><h2>${esc(name)}</h2><p>${cleared.has(i+1)?'ECHO DEFEATED':'EMPOWERED GUARDIAN AWAITS'}</p><button class="orca-btn" data-action="bonus-level" data-bonus-index="${i+1}">${cleared.has(i+1)?'Replay Echo':'Enter Stage'}</button></article>`).join('');
    const finalUnlocked=this.runtime.progression.isFinalStageUnlocked?.()??false;
    const finalEntry=finalUnlocked?`<section class="bonus-stage bonus-final"><small>ULTIMATE CHALLENGE · UNLOCKED</small><h2>The Convergence</h2><p>All seven guardian echoes have fallen. Face the Primordial Convergence.</p>${this.#button('Enter the Final Stage','final-stage','primary')}</section>`:`<p class="orca-hint">THE CONVERGENCE · ${this.runtime.progression.completedBonusLevels?.length??0}/7 echoes defeated</p>`;
    return this.#shell('The Seven Echoes',`<p class="orca-lead">Seven remixed arenas. Seven guardians reborn with new attacks.</p><div class="bonus-stage-grid">${cards}</div>${finalEntry}<div class="orca-actions">${this.#button('Back to Expedition Atlas','map')}</div>`,'SECRET BONUS CAMPAIGN');
  }
  showBonusVictory({bonusIndex=1,bossId,playerName=this.runtime.player.name}={}) { const next=bonusIndex<7?this.#button('Next Echo','bonus-next','primary'):this.#button('Return to Echo Atlas','bonus-campaign','primary'); return this.#shell('Echo Vanquished',`<p class="orca-lead">${esc(playerName)} defeated ${esc(BOSS_DEFS[bossId]?.name??bossId)} — Bonus Stage ${bonusIndex}/7.</p><div class="orca-actions">${next}${this.#button('Seven Echoes','bonus-campaign')}${this.#button('World Map','map')}</div>`,'BONUS GUARDIAN DEFEATED'); }
  updateHUD(data = {}) {
    const state = this.runtime.state, prog = this.#state(), milestone = this.runtime.score.getMilestoneProgress();
    const level = data.level ?? prog.currentLevel, world = data.world ?? GAME_CONFIG.worlds.find(w=>w.levels.includes(level))?.name ?? 'Unknown';
    const active = this.runtime.powerUps.getActivePowerUp();
    const worldIndex = Math.max(0, GAME_CONFIG.worlds.findIndex(w => w.levels.includes(Number(level))));
    const levelText = typeof level==='string'?level:`${level}/${GAME_CONFIG.progression.totalLevels}`;
    const difficulty = (data.difficulty??prog.difficulty).toUpperCase(), lives = this.runtime.lives.getLives();
    const bar = Math.max(0,Math.min(100,milestone.progress/milestone.threshold*100));
    const boss = data.bossHealth==null ? null : Math.max(0,Math.round(data.bossHealth));
    const name = data.playerName??this.runtime.player.name;
    // One thin strip of icon chips. The full wording lives in each chip's tooltip and aria-label.
    const chip = (cls, icon, text, label, extra='') => `<div class="hud-chip ${cls}" title="${esc(label)}" aria-label="${esc(label)}"><i aria-hidden="true">${icon}</i>${text===''?'':`<b>${esc(text)}</b>`}${extra}</div>`;
    const chips = [
      chip('hud-player','◉',name,`PLAYER: ${name}`),
      chip('hud-level',HUD_WORLD_GLYPHS[worldIndex]??'✦',levelText,`WORLD: ${world} · LEVEL: ${levelText}`),
      chip('hud-mode',difficulty==='HARD'?'⚔':'☺','',`MODE: ${difficulty}`),
      chip('hud-lives','♥',lives,`LIVES: ${lives}`),
      chip('hud-score','★',this.runtime.score.getScore().toLocaleString(),`SCORE: ${this.runtime.score.getScore().toLocaleString()} · NEXT LIFE: ${milestone.remaining.toLocaleString()} pts`,`<span class="hud-meter" style="--progress:${bar}%"></span>`),
      chip('hud-deaths','☠',this.runtime.lives.deathCount ?? state.player.deathCount ?? 0,`DEATHS: ${this.runtime.lives.deathCount ?? state.player.deathCount ?? 0}`),
      chip(`hud-power${active?' is-active':''}`,'⚡',active?.name??'',`POWER-UP: ${active?.name??'None'}`),
      boss==null ? '' : chip('hud-boss','♛',`${boss}%`,`BOSS: ${boss}%`,`<span class="hud-meter boss-health-fill" style="--progress:${Math.min(100,boss)}%"></span>`)
    ];
    this.root.querySelector('[data-hud]')?.remove();
    const html=chips.join('');
    if (typeof document === 'undefined') return { className:'orca-hud', innerHTML:html, dataset:{hud:''} };
    const hud=document.createElement('aside'); hud.className='orca-hud'; hud.dataset.hud=''; hud.setAttribute('role','group'); hud.setAttribute('aria-label','Game status'); hud.innerHTML=html;
    this.root.querySelector('.orca-ui')?.prepend(hud); return hud;
  }
  showGameplay({ level=1, world='' }={}) { const result=this.#shell('Dive in Progress', `<div class="orca-game-status" data-hud></div><div class="sonar-caption" data-sonar-caption role="status" aria-live="polite" hidden></div><div class="sonar-caption motif-progress" data-motif-progress role="status" aria-live="polite" hidden></div><div class="sonar-caption journal-notice" data-journal-notice role="status" aria-live="polite" hidden></div><div class="orca-actions">${this.#button('Badges / Profile','profile')}${this.#button('Pause','pause')}</div>`,'GAMEPLAY'); this.updateHUD({level,world}); const activeLevel=this.runtime.world?.level, number=activeLevel?.number??Number(level), motifKey=activeLevel?.finalStage?null:activeLevel?.bonus?`echo-${activeLevel.bonusIndex}`:number, motif=getMotifDefinition(motifKey), active=this.runtime.audio?.levelMotif, states=this.runtime.world?.puzzles?.states; const restored=motif?.notes.filter(note=>states?.get(note.deviceId)===(note.value??true)).length??0; this.showMotifProgress({ label: motif?.label ?? 'Level motif', solved: active?.level===motifKey?active.solved.size:restored, total: motif?.notes.length??0, completed: active?.level===motifKey&&active.completed===true || this.runtime.world?.puzzles?.completed===true }); this.mountMobileControls(); return result; }
  showProfile({ returnToDive = true } = {}) {
    const owned=new Set(this.runtime.profile?.badges??[]), worlds=GAME_CONFIG.worlds;
    const names=['Coral Crest','Reef Pearl','Tide Emblem','Kelp Knot','Green Current','Forest Seal','Frost Shard','Glacier Star','Ice Crown','Ruins Glyph','Ancient Coin','Temple Sigil','Abyss Gem','Void Mark','Deep Guardian','Hadal Lantern','Midnight Pearl','Trench Crown','Rune Compass','Bifrost Shard','Yggdrasil Heart'];
    const cards=Array.from({length:GAME_CONFIG.progression.totalLevels},(_,i)=>{
      const level=i+1,world=worlds[Math.floor(i/3)],got=owned.has(level),[accent,shadow]=BADGE_PALETTES[Math.floor(i/3)]??BADGE_PALETTES[0];
      return `<article class="badge-card ${got?'earned':'locked'}" style="--badge-colour:${accent};--badge-shadow:${shadow}"><div class="badge-art">${badgeArtwork(i,got)}<small>${String(level).padStart(2,'0')}</small></div><b>${esc(names[i]??`World Badge ${level}`)}</b><small>LEVEL ${level} · ${esc(world.name)}</small><strong>${got?'✦ COLLECTED':'◈ UNDISCOVERED'}</strong></article>`;
    }).join('');
    return this.#shell('Player Profile & Badge Collection',`<p class="orca-lead">Collect the unique emblem hidden in every level. ${owned.size}/${GAME_CONFIG.progression.totalLevels} collected.</p><div class="badge-grid">${cards}</div><div class="orca-actions">${this.#button(returnToDive?'Return to Dive':'World Map',returnToDive?'profile-back':'map')}</div>`,'PERSONAL COLLECTION');
  }
  showPauseMenu() { this.runtime.state.gameplay.paused=true; this.runtime.audio?.pauseAudio?.(); const tideTrial=this.runtime.world?.level?.tideTrial===true; return this.#shell('Paused', `<p class="orca-lead">The current dive is suspended.</p><div class="orca-actions">${this.#button('Resume','resume','primary')}${this.#button('World Map','map')}${this.#button('Settings','settings')}${this.#button('Controls','controls')}${tideTrial?'':this.#button('Save Game','save')}${this.#button('Main Menu','menu')}</div>${this.#controlsHint()}`,'PAUSE'); }
  showControls() {
    const coop = `
      <section class="controls-section">
        <h2>Player 1 · Keyboard</h2>
        <table class="controls-table"><tbody>
          <tr><th>Move</th><td>A / D</td></tr>
          <tr><th>Swim up</th><td>W / Space</td></tr>
          <tr><th>Swim down</th><td>S</td></tr>
          <tr><th>Shoot Seedshot</th><td>F / X</td></tr>
          <tr><th>Interact</th><td>E</td></tr>
          <tr><th>Pulse sonar · scan creatures</th><td><kbd>Q</kbd></td></tr>
          <tr><th>Whistle</th><td>C</td></tr>
          <tr><th>Low pulse</th><td>V</td></tr>
          <tr><th>Contact call</th><td>B</td></tr>
        </tbody></table>
      </section>
      <section class="controls-section">
        <h2>Player 2 · Keyboard</h2>
        <table class="controls-table"><tbody>
          <tr><th>Move</th><td>← / →</td></tr>
          <tr><th>Swim up / down</th><td>↑ / ↓</td></tr>
          <tr><th>Shoot Seedshot</th><td>Enter</td></tr>
          <tr><th>Interact</th><td>Numpad 0</td></tr>
          <tr><th>Pulse sonar · scan creatures</th><td><kbd>Numpad .</kbd></td></tr>
          <tr><th>Whistle</th><td>Numpad *</td></tr>
          <tr><th>Low pulse</th><td>Numpad +</td></tr>
          <tr><th>Contact call</th><td>Numpad −</td></tr>
        </tbody></table>
      </section>`;
    return this.#shell('Controls', `<p class="orca-lead">Keyboard reference for solo play and local co-op.</p>
      <section class="controls-callout"><strong>Scan animals and guardians</strong><p>Press <kbd>Q</kbd> (Player 1) or <kbd>Numpad .</kbd> (Player 2) to send a pulse-sonar ping. Aim to be near an undiscovered creature to add it to the Expedition Journal. Guardians can be scanned during their active encounter.</p><p>Open <strong>Expedition Atlas → Expedition Journal</strong> to read the field notes you have collected.</p></section>
      <div class="controls-grid">${coop}</div>
      <p class="orca-hint">Solo play uses Player 1's keys. In two-player co-op, both players use their own key sets at the same time.</p>
      <div class="orca-actions">${this.#button('Back','back')}</div>`, 'KEYBOARD REFERENCE');
  }
  showSettings() { const a=this.runtime.audio, settings=this.runtime.state.settings; return this.#shell('Settings', `<div class="orca-form"><label class="orca-toggle">Music <input type="checkbox" name="music" ${a?.musicEnabled!==false?'checked':''}></label><label class="orca-toggle">Sound effects <input type="checkbox" name="sound" ${a?.soundEnabled!==false?'checked':''}></label><label class="orca-toggle">Sound Radar <input type="checkbox" name="soundRadarEnabled" ${settings.soundRadarEnabled!==false?'checked':''}></label><label class="orca-toggle">Sonar captions <input type="checkbox" name="sonarCaptionsEnabled" ${settings.sonarCaptionsEnabled!==false?'checked':''}></label><label class="orca-toggle">Show level introductions <input type="checkbox" name="showLevelIntroductions" ${this.showLevelIntroductions?'checked':''}></label><p class="orca-hint">Sound Radar gives positional sonar audio and off-screen direction markers. Captions show a short direction and distance cue for each sonar return. Both can be used independently.</p><p class="orca-hint">When level introductions are disabled, levels start immediately without their story introduction.</p><div class="orca-actions">${this.#button('Back','back')}</div></div>`,'AUDIO & ACCESSIBILITY'); }
  showLevelIntroduction(level) {
    const number=Number(level), story=LEVEL_INTRODUCTIONS[number-1];
    if(!Number.isInteger(number)||!story) throw new RangeError(`No introduction is defined for level ${level}`);
    this.pendingLevel=number;
    return this.#shell(story.title, `<div class="level-introduction"><p class="level-intro-kicker">${esc(story.world)} · LEVEL ${String(number).padStart(2,'0')}</p><p class="level-intro-protagonist"><strong>STORY PROTAGONIST: KOA THE ORCA</strong></p><p class="level-intro-companion"><strong>ALLY IN THIS CHAPTER: ${esc(story.companion.name)}</strong><br>${esc(story.companion.role)}</p><p class="level-intro-copy">${esc(story.text)}</p><p class="level-intro-objective">YOUR MISSION: Reach the far end of the course and uncover what waits beyond.</p><div class="orca-actions">${this.#button('Begin Level','start-level-confirm','primary')}${this.#button('Back to World Map','level-intro-back')}</div></div>`,'EXPEDITION BRIEFING');
  }
  #launchLevel(level) { this.pendingLevel=null; this.onStartLevel?.(level); this.onInput?.({type:'startLevel',level}); }
  #requestLevelStart(level) {
    const number=Number(level);
    if(this.showLevelIntroductions) return this.showLevelIntroduction(number);
    return this.#launchLevel(number);
  }
  #drawVictoryPreview(canvas, animation, duration=2.8) { if(!canvas || typeof requestAnimationFrame!=='function')return; const ctx=canvas.getContext('2d'); const player=new Orca({x:canvas.width/2-33,y:canvas.height/2-22,name:this.runtime.player.name,color:this.runtime.player.color,characterType:this.runtime.player.characterType}); player.triggerVictoryAnimation(animation,duration); this._previewPlayer=player; let previous=0; const draw=now=>{if(this._previewPlayer!==player)return;const dt=previous?Math.min((now-previous)/1000,.05):0;previous=now;player.animation.update(dt);ctx.clearRect(0,0,canvas.width,canvas.height);ctx.fillStyle='#07334d';ctx.fillRect(0,0,canvas.width,canvas.height);for(let i=0;i<10;i++){ctx.fillStyle='rgba(180,245,255,.25)';ctx.beginPath();ctx.arc((i*31+now*.015)%canvas.width,(i*19+now*.01)%canvas.height,2+i%3,0,Math.PI*2);ctx.fill();}player.render(ctx,0);this._previewFrame=requestAnimationFrame(draw);};this._previewFrame=requestAnimationFrame(draw); }
  showVictory({ level=this.#state().currentLevel, animation=null, playerName=this.runtime.player.name }={}) { const chosen=animation??VICTORY_BY_LEVEL[(level-1)%VICTORY_BY_LEVEL.length]; this.runtime.player.triggerVictoryAnimation(chosen); const root=this.#shell('Level Complete', `<p class="orca-lead">${esc(playerName)} cleared level ${level}.</p><canvas class="orca-victory-preview" data-victory-preview width="320" height="160" aria-label="${esc(chosen)} victory animation"></canvas><div class="orca-actions">${this.#button('World Map','map')}${this.#button('Continue','continue','primary')}</div>`,'VICTORY'); this.#drawVictoryPreview(root.querySelector('[data-victory-preview]'),chosen); return root; }
  showBossVictory({ bossId='boss', level=this.#state().currentLevel, playerName=this.runtime.player.name, animation=null }={}) { const chosen=animation??VICTORY_BY_LEVEL[(level-1)%VICTORY_BY_LEVEL.length], bossName=BOSS_DEFS[bossId]?.name ?? bossId; this.runtime.player.triggerVictoryAnimation(chosen); const root=this.#shell('Boss Defeated', `<p class="orca-lead">${esc(playerName)} defeated ${esc(bossName)}.</p><canvas class="orca-victory-preview" data-victory-preview width="320" height="160" aria-label="${esc(chosen)} victory animation"></canvas>${this.#button('World Map','map')}`,'BOSS VICTORY'); this.#drawVictoryPreview(root.querySelector('[data-victory-preview]'),chosen); return root; }
  showFinalEnding({ playerName=this.runtime.player.name, convergence=false }={}) { this.runtime.player.triggerVictoryAnimation('grand victory leap',4); const root=this.#shell(convergence?'The Convergence Is Broken':'Guardian of the Abyss', `<p class="orca-lead">${esc(playerName)}, ${convergence?'you have defeated the Primordial Convergence—the combined might of every guardian. Every realm is finally at peace.':'all seven worlds are safe. Your journey becomes legend.'}</p><canvas class="orca-victory-preview" data-victory-preview width="320" height="160" aria-label="Grand victory leap"></canvas><div class="orca-actions">${this.#button('World Map','map')}${this.#button('Main Menu','menu')}</div>`,'THE FINAL ENDING'); this.#drawVictoryPreview(root.querySelector('[data-victory-preview]'),'grand victory leap',4); return root; }
  showRecoveryScreen({ difficulty=this.#state().difficulty }={}) { return this.#shell('Back to the Current', `<p class="orca-lead">Your orca has recovered. Your score and progress are preserved.</p><div class="orca-form"><label>Difficulty<select name="recoveryDifficulty"><option value="easy" ${difficulty==='easy'?'selected':''}>Easy</option><option value="hard" ${difficulty==='hard'?'selected':''}>Hard</option></select></label>${this.#button('Resume Dive','recover','primary')}${this.#button('World Map','map')}</div>`,'RECOVERY'); }
  showLoadSave() { return this.#shell('Load Save', `<div class="orca-form"><label>Choose JSON save<input type="file" accept="application/json,.json" data-save-file></label><p class="orca-hint" data-save-message>Choose a save file to validate and load it.</p>${this.#button('Back','menu')}</div>`,'PORTABLE SAVE'); }
  showMotifProgress({ label = 'Level motif', solved = 0, total = 0, completed = false } = {}) {
    const element = this.root.querySelector('[data-motif-progress]');
    if (!element) return false;
    const count = Math.max(0, Math.min(Number.isInteger(total) ? total : 0,
      Number.isInteger(solved) ? solved : 0));
    element.textContent = completed
      ? `${label} complete`
      : `${label} · ${'●'.repeat(count)}${'○'.repeat(Math.max(0, total - count))}`;
    element.setAttribute?.('aria-label', completed
      ? `${label} complete`
      : `${label} progress: ${count} of ${total} puzzle notes`);
    element.hidden = total <= 0;
    return true;
  }

  showSonarCaption(event = {}, player = this.runtime.player) {
    const node = this.root.querySelector('[data-sonar-caption]');
    if (!node) return false;
    this._sonarCaptionQueue ??= [];
    this._sonarCaptionQueue.push(formatSonarCaption(event, player));
    if (this._sonarCaptionQueue.length > 6) this._sonarCaptionQueue.shift();
    if (this._sonarCaptionActive) return true;
    this._sonarCaptionActive = true;
    const showNext = () => {
      const caption = this._sonarCaptionQueue.shift();
      if (!caption) { node.hidden = true; this._sonarCaptionActive = false; this._sonarCaptionTimer = undefined; return; }
      node.textContent = caption; node.hidden = false;
      this._sonarCaptionTimer = setTimeout(showNext, 1200);
    };
    showNext();
    return true;
  }
  showMobileControls() { return `<nav class="orca-mobile-controls" aria-label="Touch controls">${[['left','◀'],['right','▶'],['jump','SWIM UP'],['down','SWIM DOWN'],['shoot','SHOOT'],['callWhistle','WHISTLE'],['callPulse','LOW PULSE'],['callContact','CONTACT CALL']].map(([k,l])=>`<button type="button" data-control="${k}">${l}</button>`).join('')}</nav>`; }
  #handleClick(e) {
    const control = e.target.closest?.('[data-control]');
    if (control?.dataset?.control) {
      // Pointer input is handled by pointerdown/up. Only synthesize a short press
      // for keyboard/assistive-technology clicks, which have detail === 0.
      if (e.detail !== 0) return;
      const key = control.dataset.control;
      this.onInput?.({ type: 'control', control: key, pressed: true });
      queueMicrotask(() => this.onInput?.({ type: 'control', control: key, pressed: false }));
      return;
    }
    const b=e.target.closest('[data-action]'); if(!b) return; const a=b.dataset.action;
    if(a==='menu'){this.runtime.state.gameplay.paused=false;this.onMainMenu?.();this.showMainMenu();}
    else if(a==='back'){if(this.runtime.world?.level && this.runtime.state.gameplay.paused)this.showPauseMenu();else this.showMainMenu();}
    else if(a==='setup') this.showCharacterSetup();
    else if(a==='tide-trials') this.showTideTrials();
    else if(a==='tide-tier') { const trial=this.dailyTideTrials?.[b.dataset.tier]; if(trial)this.onStartTideTrial?.(trial); }
    else if(a==='tide-share') { try { const code=this.root.querySelector('[name=shareCode]')?.value??''; const trial=generateTideTrialFromShareCode(code); this.onStartTideTrial?.(trial); } catch(error) { const message=this.root.querySelector('[data-tide-share-message]'); if(message)message.textContent='Share code rejected: '+error.message; } }
    else if(a==='players'){this.runtime.setPlayerCount?.(this.#isCoop()?1:2);this.showMainMenu();}
    else if(a==='map') this.showWorldMap();
    else if(a==='journal') this.showJournal();
    else if(a==='bonus-campaign') this.showBonusCampaign();
    else if(a==='bonus-level') { const owned=new Set(this.runtime.profile?.badges??[]); if(Array.from({length:GAME_CONFIG.progression.totalLevels},(_,i)=>i+1).every(n=>owned.has(n)))this.onStartBonusLevel?.(Number(b.dataset.bonusIndex)); }
    else if(a==='bonus-next') { const next=(this.runtime.world?.level?.bonusIndex??0)+1; if(next<=7)this.onStartBonusLevel?.(next); }
    else if(a==='final-stage') this.onStartFinalLevel?.();
    else if(a==='settings') this.showSettings();\n    else if(a==='controls') this.showControls();
    else if(a==='load') this.showLoadSave();
    else if(a==='save'){try{this.runtime.saves.downloadSave();}catch(error){this.#shell('Save Failed',`<p class="orca-lead">${esc(error.message)}</p>${this.#button('Back','menu')}`,'SAVE ERROR');}}
    else if(a==='profile'){this.runtime.state.gameplay.paused=true;this.showProfile({returnToDive:true});}
    else if(a==='profile-back'){this.runtime.state.gameplay.paused=false;this.showGameplay({level:this.runtime.world?.levelLabel||this.#state().currentLevel,world:this.runtime.world?.level?.world?.name??''});}
    else if(a==='pause') this.showPauseMenu();
    else if(a==='resume'){this.runtime.state.gameplay.paused=false;this.runtime.audio?.resumeAudio?.();this.onInput?.({type:'resume'});}
    else if(a==='begin') this.#submitSetup();
    else if(a==='level'){const level=Number(b.dataset.level);this.runtime.progression.setCurrentLevel(level);this.#requestLevelStart(level);}
    else if(a==='continue'){const level=this.#state().currentLevel;this.#requestLevelStart(level);}
    else if(a==='start-level-confirm'){const level=this.pendingLevel;if(level)this.#launchLevel(level);}
    else if(a==='level-intro-back'){this.pendingLevel=null;this.showWorldMap();}
    else if(a==='recover'){const d=this.root.querySelector('[name="recoveryDifficulty"]')?.value;if(d!==this.#state().difficulty)this.runtime.progression.setDifficulty(d,{reason:'all-lives-lost'});this.runtime.state.gameplay.paused=false;this.onInput?.({type:'recover'});}
    else if(a==='boss-celebrate') this.runtime.player.triggerVictoryAnimation(b.dataset.animation??'grand victory leap');
  }
  #submitSetup(){const f=this.root.querySelector('[data-form="setup"]');if(!f?.reportValidity())return;const fd=new FormData(f), name=String(fd.get('name')).trim(), colour=String(fd.get('colour')), difficulty=String(fd.get('difficulty')), characterType=String(fd.get('characterType'));this.runtime.player.customize({name,color:colour,characterType});if(name.toUpperCase()==='GTA6'){this.runtime.progression.unlockAllLevels();this.runtime.progression.unlockBonusCampaign({source:'GTA6 cheat'});this.runtime.profile.badges=Array.from({length:GAME_CONFIG.progression.totalLevels},(_,i)=>i+1);this.runtime.profile.cheatUnlocked=true;}this.characterType=characterType;if(difficulty!==this.#state().difficulty)this.runtime.progression.setDifficulty(difficulty,{reason:'initialization'});this.runtime.state.player.name=name;this.runtime.state.player.color=colour;this.runtime.state.player.characterType=characterType;this.onInput?.({type:'profile',name,colour,difficulty,characterType});this.showWorldMap();}
  #handleChange(e){if(this.#handleCoopChange(e))return;if(e.target.name==='colour')this.#drawPreview(this.root.querySelector('[data-preview]'),e.target.value,this.characterType);if(e.target.name==='characterType'){this.characterType=e.target.value;this.#drawPreview(this.root.querySelector('[data-preview]'),this.root.querySelector('[name="colour"]')?.value??'classic',this.characterType);const selected=GAME_CONFIG.playableCharacters.find(ch=>ch.id===this.characterType);const caption=this.root.querySelector('[data-character-caption]');if(caption)caption.textContent=selected?`${selected.name.toUpperCase()} · ${selected.description.toUpperCase()}`:'YOUR CHARACTER';const backstory=this.root.querySelector('[data-character-backstory]');if(backstory)backstory.textContent=selected?.backstory??'';}if(e.target.name==='music')this.runtime.audio?.setMusicEnabled(e.target.checked);if(e.target.name==='sound')this.runtime.audio?.setSoundEnabled(e.target.checked);if(e.target.name==='showLevelIntroductions'){this.showLevelIntroductions=Boolean(e.target.checked);this.runtime.state.settings.showLevelIntroductions=this.showLevelIntroductions;}if(e.target.name==='soundRadarEnabled')this.runtime.state.settings.soundRadarEnabled=Boolean(e.target.checked);if(e.target.name==='sonarCaptionsEnabled')this.runtime.state.settings.sonarCaptionsEnabled=Boolean(e.target.checked);if(e.target.matches('[data-save-file]'))this.#loadFile(e.target.files?.[0]);}
  async #loadFile(file){if(!file)return;const message=this.root.querySelector('[data-save-message]');try{const result=await this.runtime.saves.loadSave(file);if(!result?.loaded)throw new Error(result?.errors?.join('; ')??'Save could not be loaded');if(this.runtime.world?.level){const level=this.runtime.world.level;if(this.runtime.world.completed){this.runtime.world.showCompletionScreen();}else if(this.runtime.state.gameplay.paused)this.showPauseMenu();else this.showGameplay({level:this.runtime.world.levelLabel,world:level.world.name});}else this.showWorldMap();}catch(error){if(message)message.textContent=`Save rejected: ${error.message}`;}}
  #handlePointer(e,down){
    if(down){
      const button=e.target.closest?.('[data-control]');
      if(!button || this._activePointers.has(e.pointerId)) return;
      e.preventDefault();
      const key=button.dataset.control;
      const alreadyHeld=[...this._activePointers.values()].some(active=>active.key===key);
      this._activePointers.set(e.pointerId,{key,button});
      button.setPointerCapture?.(e.pointerId);
      this.input[key]=true;
      button.classList.add('pressed');
      if(!alreadyHeld)this.onInput?.({type:'control',control:key,pressed:true});
      return;
    }
    const active=this._activePointers.get(e.pointerId);
    if(!active)return;
    this._activePointers.delete(e.pointerId);
    const stillHeld=[...this._activePointers.values()].some(pointer=>pointer.key===active.key);
    if(!stillHeld){
      this.input[active.key]=false;
      this.onInput?.({type:'control',control:active.key,pressed:false});
    }
    if(![...this._activePointers.values()].some(pointer=>pointer.button===active.button))active.button.classList.remove('pressed');
  }
  mountMobileControls(){
    this.root.querySelector('.orca-mobile-controls')?.remove();
    const host=this.root.querySelector('.orca-ui')??this.root;
    host.insertAdjacentHTML('beforeend',this.showMobileControls());
    const nav=host.querySelector('.orca-mobile-controls');
    // Bind directly to each control as well as the root delegation. This keeps
    // controls responsive when an overlay or embedded host interferes with bubbling.
    nav?.querySelectorAll('[data-control]').forEach(button=>{
      button.addEventListener('pointerdown',this._pointerDown);
      button.addEventListener('pointerup',this._pointerUp);
      button.addEventListener('pointercancel',this._pointerUp);
      button.addEventListener('lostpointercapture',this._pointerUp);
    });
    return nav;
  }
  dispose(){
    for(const active of this._activePointers.values())active.button.classList.remove('pressed');
    for(const key of Object.keys(this.input)){if(this.input[key])this.onInput?.({type:'control',control:key,pressed:false});this.input[key]=false;}
    this._activePointers.clear();
    this.#stopPreview();
    if (this._sonarCaptionTimer !== undefined) clearTimeout(this._sonarCaptionTimer);
    this.root.removeEventListener('click',this._click);this.root.removeEventListener('change',this._change);this.root.removeEventListener('pointerdown',this._pointerDown);this.root.removeEventListener('pointerup',this._pointerUp);this.root.removeEventListener('pointercancel',this._pointerUp);this.root.removeEventListener('lostpointercapture',this._pointerUp);this.root.replaceChildren();
  }
}

export const createUIManager = options => new UIManager(options);
