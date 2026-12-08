import test from 'node:test';
import assert from 'node:assert/strict';
import { UIManager, formatSonarCaption } from '../../src/ui/UIManager.js';
import { createGameRuntime } from '../../src/main.js';
import { GAME_CONFIG } from '../../src/game-config.js';
import { LEVEL_INTRODUCTIONS } from '../../src/worlds/level-introductions.js';

class FakeRoot {
  constructor(){this.innerHTML='';this.listeners={};this.children=[];}
  addEventListener(n,fn){this.listeners[n]=fn;}
  removeEventListener(n){delete this.listeners[n];}
  replaceChildren(){this.innerHTML='';this.children=[];}
  querySelector(selector){return this.nodes?.[selector]??null;}
  insertAdjacentHTML(_where,html){this.innerHTML+=html;}
}
function fixture(){const root=new FakeRoot();const runtime=createGameRuntime({audioEnabled:false});const ui=new UIManager({root,runtime});return {root,runtime,ui};}

test('every level briefing clearly identifies Koa the orca as the story protagonist',()=>{
  const {root,ui}=fixture();
  for(let level=1;level<=GAME_CONFIG.progression.totalLevels;level++){
    ui.showLevelIntroduction(level);
    assert.ok(root.innerHTML.includes('STORY PROTAGONIST: KOA THE ORCA'),`level ${level} identifies Koa as the orca protagonist`);
  }
});

test('all level briefings feature the wider playable cast alongside Koa',()=>{
  const {root,ui}=fixture();
  const featured=new Set();
  for(let level=1;level<=GAME_CONFIG.progression.totalLevels;level++){
    ui.showLevelIntroduction(level);
    assert.ok(root.innerHTML.includes('STORY PROTAGONIST: KOA THE ORCA'));
    assert.ok(root.innerHTML.includes('ALLY IN THIS CHAPTER:'));
    assert.ok(root.innerHTML.includes('Pip the Raccoon')||root.innerHTML.includes('Neri the Octopus')||root.innerHTML.includes('Fenn the Fox'));
    if(root.innerHTML.includes('Pip the Raccoon'))featured.add('raccoon');
    if(root.innerHTML.includes('Neri the Octopus'))featured.add('octopus');
    if(root.innerHTML.includes('Fenn the Fox'))featured.add('fox');
  }
  assert.deepEqual([...featured].sort(),['fox','octopus','raccoon']);
});

test('main menu exposes adventure, map, save/load and settings actions',()=>{const {root,ui}=fixture();ui.showMainMenu();for(const x of ['Start Adventure','World Map','Load Save','Save Game','Settings'])assert.ok(root.innerHTML.includes(x));});
test('controls page explains sonar scanning and lists the keyboard bindings for both players',()=>{
  const {root,ui}=fixture();
  ui.showMainMenu();
  assert.match(root.innerHTML,/data-action="controls"/);
  ui.showControls();
  for(const label of ['Scan animals and guardians','Pulse sonar','Q','Numpad .','Expedition Journal','Player 1','Player 2','Shoot Seedshot','Interact']) assert.ok(root.innerHTML.includes(label),`controls page includes ${label}`);
  assert.match(root.innerHTML,/data-action="back"/);
});
test('controls page is accessible from the pause menu and Back returns to pause',()=>{
  const {root,runtime,ui}=fixture();
  ui.showPauseMenu();
  assert.match(root.innerHTML,/data-action="controls"/);
  root.listeners.click({target:{closest:()=>({dataset:{action:'controls'}})}});
  assert.match(root.innerHTML,/Scan animals and guardians/);
  root.listeners.click({target:{closest:()=>({dataset:{action:'back'}})}});
  assert.match(root.innerHTML,/Paused/);
  assert.equal(runtime.state.gameplay.paused,true);
});
test('character setup renders name, palette, difficulty and orca preview canvas',()=>{const {root,ui}=fixture();ui.showCharacterSetup();for(const x of ['name="name"','name="colour"','name="difficulty"','data-preview'])assert.ok(root.innerHTML.includes(x));});
test('world map renders all twenty-one level nodes and seven boss markers',()=>{const {root,ui}=fixture();ui.showWorldMap();assert.equal((root.innerHTML.match(/class="map-node/g)||[]).length,21);assert.equal((root.innerHTML.match(/class="map-boss/g)||[]).length,7);});
test('Expedition Atlas links to a Journal and the Journal shows locked and discovered field notes', () => {
  const { root, runtime, ui } = fixture(); ui.showWorldMap();
  assert.match(root.innerHTML, /data-action="journal"/);
  runtime.profile.journalSpecies = ['clownfish']; ui.showJournal();
  assert.match(root.innerHTML, /1\/22 discoveries recorded across seven realms/); assert.match(root.innerHTML, /Clownfish/);
  assert.match(root.innerHTML, /Unknown creature/); assert.match(root.innerHTML, /protective mucus coating/);
  assert.match(root.innerHTML, /Sunken Ruins/); assert.match(root.innerHTML, /Hadal Depths/);
  assert.match(root.innerHTML, /Coral Warden/); assert.match(root.innerHTML, /Guardian/);
});

test('world map subtitle interpolates the live level and guardian totals',()=>{const {root,ui}=fixture();ui.showWorldMap();assert.ok(root.innerHTML.includes('EXPEDITION ATLAS · 21 LEVELS · 7 GUARDIANS'));assert.ok(!root.innerHTML.includes('${totalLevels}')&&!root.innerHTML.includes('${totalBosses}'));});
test('world map distinguishes Hard Gold, Easy-only, available and locked',()=>{const {root,runtime,ui}=fixture();runtime.progression.completeLevel({level:1,difficulty:'hard'});runtime.progression.completeLevel({level:2,difficulty:'easy'});ui.showWorldMap();assert.match(root.innerHTML,/map-node gold/);assert.match(root.innerHTML,/map-node green/);assert.match(root.innerHTML,/map-node available/);assert.match(root.innerHTML,/map-node locked/);});
test('world map preserves Gold even when an Easy completion also exists',()=>{const {root,runtime,ui}=fixture();runtime.progression.completeLevel({level:1,difficulty:'hard'});runtime.progression.completeLevel({level:1,difficulty:'easy'});ui.showWorldMap();assert.match(root.innerHTML,/map-node gold/);});
test('HUD includes all required player and progression fields',()=>{const {root,ui}=fixture();ui.showMainMenu();const hud=ui.updateHUD({bossHealth:72});for(const x of ['PLAYER','WORLD','LEVEL','MODE','LIVES','SCORE','NEXT LIFE','DEATHS','POWER-UP','BOSS'])assert.ok(hud.innerHTML.includes(x));});
test('level victory invokes the actual player animation API',()=>{const {root,runtime,ui}=fixture();let called=null;runtime.player.triggerVictoryAnimation=n=>(called=n,n);ui.showVictory({level:3,playerName:'Mako'});assert.equal(called,'leap/splash');assert.ok(root.innerHTML.includes('data-victory-preview'));assert.ok(!root.innerHTML.includes('Animation running'));});
test('boss victory and final ending invoke player animations',()=>{const {root,runtime,ui}=fixture();const calls=[];runtime.player.triggerVictoryAnimation=n=>calls.push(n);ui.showBossVictory({level:4,bossId:'kelp-guardian'});assert.ok(root.innerHTML.includes('Kelp Guardian'),'boss id resolves to its display name');ui.showFinalEnding();assert.deepEqual(calls,['treasure chest spin','grand victory leap']);assert.ok(root.innerHTML.includes('data-victory-preview'));});
test('recovery screen offers difficulty selection without owning recovery mechanics',()=>{const {root,ui}=fixture();ui.showRecoveryScreen();assert.ok(root.innerHTML.includes('recoveryDifficulty'));assert.ok(root.innerHTML.includes('Resume Dive'));});
test('settings expose radar, captions, audio and level-introduction toggles enabled by default',()=>{const {root,ui}=fixture();ui.showSettings();for(const name of ['music','sound','soundRadarEnabled','sonarCaptionsEnabled','showLevelIntroductions'])assert.match(root.innerHTML,new RegExp(`name="${name}" checked`));assert.ok(root.innerHTML.includes('data-action="back"'));});
test('settings changes update the live sonar preferences',()=>{
  const {root,runtime,ui}=fixture(); ui.showSettings();
  root.listeners.change({target:{name:'soundRadarEnabled',checked:false,matches:()=>false}});
  root.listeners.change({target:{name:'sonarCaptionsEnabled',checked:false,matches:()=>false}});
  assert.equal(runtime.state.settings.soundRadarEnabled,false);
  assert.equal(runtime.state.settings.sonarCaptionsEnabled,false);
});
test('sonar captions describe horizontal, vertical and distance direction',()=>{
  assert.equal(formatSonarCaption({x:900,y:100,originX:100,originY:100,range:1000}), 'Echo: right, close');
  assert.equal(formatSonarCaption({x:0,y:900,originX:100,originY:100,range:1000}), 'Echo: below, left, far');
  assert.equal(formatSonarCaption({x:110,y:100,originX:100,originY:100,range:1000}), 'Echo: ahead, close');
});
test('mobile controls expose horizontal movement, swim up/down and shooting',()=>{const {root,ui}=fixture();ui.showMainMenu();ui.mountMobileControls();for(const key of ['left','right','jump','down','shoot'])assert.ok(root.innerHTML.includes(`data-control="${key}"`));assert.ok(root.innerHTML.includes('SWIM UP'));assert.ok(root.innerHTML.includes('SWIM DOWN'));});
test('UI disposal unregisters event listeners',()=>{const {root,ui}=fixture();ui.dispose();assert.deepEqual(root.listeners,{});});
test('gameplay view reserves an accessible live region for sonar captions',()=>{const {root,ui}=fixture();ui.showGameplay();assert.match(root.innerHTML,/data-sonar-caption role="status" aria-live="polite" hidden/);});
test('pause menu pauses the shared runtime state and audio scheduler',()=>{const {runtime,ui}=fixture();ui.showPauseMenu();assert.equal(runtime.state.gameplay.paused,true);});
test('UI is attachable from the Agent 0 composition root',()=>{const root=new FakeRoot();const runtime=createGameRuntime({uiRoot:root,audioEnabled:false});assert.ok(runtime.ui instanceof UIManager);runtime.ui.showMainMenu();assert.ok(root.innerHTML.includes('Orca Adventure'));runtime.dispose();});

test('mobile controls support simultaneous pointers and release each action independently',()=>{
  const {root,runtime,ui}=fixture();
  const actions=[];
  ui.onInput=action=>{actions.push(action);runtime.input.setControl(action.control,action.pressed);};
  const button=control=>({dataset:{control},classList:{values:new Set(),add(v){this.values.add(v);},remove(v){this.values.delete(v);}},setPointerCapture(){}});
  const left=button('left'), jump=button('jump');
  const down=(pointerId,target)=>root.listeners.pointerdown({pointerId,target:{closest:()=>target},preventDefault(){}});
  const up=pointerId=>root.listeners.pointerup({pointerId});
  down(1,left);down(2,jump);
  assert.equal(runtime.input.isDown('left'),true);
  assert.equal(runtime.input.isDown('jump'),true);
  up(1);
  assert.equal(runtime.input.isDown('left'),false);
  assert.equal(runtime.input.isDown('jump'),true);
  up(2);
  assert.equal(runtime.input.isDown('jump'),false);
  assert.deepEqual(actions.map(a=>[a.control,a.pressed]),[['left',true],['jump',true],['left',false],['jump',false]]);
  runtime.dispose();
});

test('character setup includes orca raccoon and octopus with selected-character field',()=>{
  const {root,ui}=fixture();
  ui.showCharacterSetup();
  assert.ok(root.innerHTML.includes('name="characterType"'));
  assert.ok(root.innerHTML.includes('value="orca"'));
  assert.ok(root.innerHTML.includes('value="raccoon"'));
  assert.ok(root.innerHTML.includes('value="octopus"'));
  assert.ok(root.innerHTML.includes('Quick paws and agile movement'));
});

test('gameplay screen provides an accessible journal discovery announcement region', () => {
  const { root, ui } = fixture(); ui.showGameplay();
  assert.match(root.innerHTML, /data-journal-notice role="status" aria-live="polite" hidden/);
  const notice = { hidden: true, textContent: '' }; root.nodes = { '[data-journal-notice]': notice };
  assert.equal(ui.showSpeciesLogged({ species: { name: 'Reef crab' } }), true);
  assert.equal(notice.hidden, false); assert.equal(notice.textContent, 'Species logged: Reef crab');
});

test('gameplay HUD has a profile badge collection button and profile page shows all 21 badges',()=>{const {root,runtime,ui}=fixture();ui.showGameplay({level:4,world:'Sunken Ruins'});assert.match(root.innerHTML,/data-action="profile"/);ui.showProfile();assert.equal((root.innerHTML.match(/class="badge-card/g)||[]).length,21);assert.match(root.innerHTML,/0\/21 collected|0\/21 collected/i);runtime.profile.badges.push(4);ui.showProfile();assert.match(root.innerHTML,/LEVEL 4 · Sunken Ruins/);assert.match(root.innerHTML,/COLLECTED/);});
test('badge collection uses illustrated world-themed SVG medallions',()=>{const {root,ui}=fixture();ui.showProfile();assert.equal((root.innerHTML.match(/class="badge-emblem"/g)||[]).length,21);assert.match(root.innerHTML,/badge-ribbon/);assert.match(root.innerHTML,/Yggdrasil Heart/);});
test('profile button opens collection and return resumes gameplay',()=>{const {root,runtime,ui}=fixture();ui.showGameplay({level:2,world:'Coral Cove'});root.listeners.click({target:{closest:()=>({dataset:{action:'profile'}})}});assert.equal(runtime.state.gameplay.paused,true);assert.match(root.innerHTML,/Player Profile/);root.listeners.click({target:{closest:()=>({dataset:{action:'profile-back'}})}});assert.equal(runtime.state.gameplay.paused,false);assert.match(root.innerHTML,/Badges \/ Profile/);});

test('mobile control clicks do not duplicate pointer input and remain keyboard accessible',async()=>{
  const {root,ui}=fixture();
  const actions=[];
  ui.onInput=action=>actions.push(action);
  const control={dataset:{control:'jump'}};
  // A pointer-generated click follows pointerdown/up and must not send a second pulse.
  root.listeners.click({detail:1,target:{closest:selector=>selector==='[data-control]'?control:null}});
  assert.deepEqual(actions,[]);
  // Keyboard/assistive-technology activation has detail === 0.
  root.listeners.click({detail:0,target:{closest:selector=>selector==='[data-control]'?control:null}});
  await new Promise(resolve=>queueMicrotask(resolve));
  assert.deepEqual(actions.map(action=>[action.control,action.pressed]),[['jump',true],['jump',false]]);
});

test('each playable character has a distinct backstory shown in character selection',()=>{
  const {root,ui}=fixture();
  ui.showCharacterSetup();
  assert.match(root.innerHTML,/class="character-backstory"/);
  assert.match(root.innerHTML,/data-character-backstory/);
  for(const character of GAME_CONFIG.playableCharacters){
    assert.ok(character.backstory.length>80,`${character.id} should have a complete backstory`);
    assert.ok(!character.backstory.includes('<'));
  }
  assert.ok(root.innerHTML.includes(GAME_CONFIG.playableCharacters.find(ch=>ch.id==='orca').backstory));
});

test('all 21 campaign levels have concise world-specific introduction text',()=>{
  assert.equal(LEVEL_INTRODUCTIONS.length,GAME_CONFIG.progression.totalLevels);
  for(const [index,intro] of LEVEL_INTRODUCTIONS.entries()){
    const world=GAME_CONFIG.worlds[Math.floor(index/3)];
    assert.equal(intro.world,world.name);
    assert.ok(intro.title.length>3&&intro.text.length>=80&&intro.text.length<=360,`level ${index+1} should have a short introduction`);
  }
});

test('choosing a campaign level shows its briefing before invoking the start callback',()=>{
  const root=new FakeRoot(),runtime=createGameRuntime({audioEnabled:false});let started=null;
  const ui=new UIManager({root,runtime,onStartLevel:level=>{started=level;}});
  runtime.progression.unlockAllLevels();
  ui.showWorldMap();
  ui._click({target:{closest:selector=>selector==='[data-action]'?{dataset:{action:'level',level:'4'}}:null}});
  assert.equal(started,null);
  assert.match(root.innerHTML,/LEVEL 04/);
  assert.match(root.innerHTML,/Sunken Ruins/);
  ui._click({target:{closest:selector=>selector==='[data-action]'?{dataset:{action:'start-level-confirm'}}:null}});
  assert.equal(started,4);
  runtime.dispose();
});

test('disabling level introductions in settings starts selected levels immediately',()=>{
  const root=new FakeRoot(),runtime=createGameRuntime({audioEnabled:false});let started=null;
  const ui=new UIManager({root,runtime,onStartLevel:level=>{started=level;}});
  runtime.progression.unlockAllLevels();
  ui.showSettings();
  ui._change({target:{name:'showLevelIntroductions',checked:false,matches:()=>false}});
  ui.showWorldMap();
  ui._click({target:{closest:selector=>selector==='[data-action]'?{dataset:{action:'level',level:'7'}}:null}});
  assert.equal(started,7);
  assert.ok(!root.innerHTML.includes('EXPEDITION BRIEFING'));
  runtime.dispose();
});

test('the main menu toggles two-player mode and lets player 2 be customised',()=>{
  const {root,runtime,ui}=fixture();
  ui.showMainMenu();
  assert.match(root.innerHTML,/Players: 1/);
  assert.doesNotMatch(root.innerHTML,/PLAYER 2/);
  root.listeners.click({target:{closest:()=>({dataset:{action:'players'}})}});
  assert.equal(runtime.playerCount,2);
  assert.match(root.innerHTML,/Players: 2 \(co-op\)/);
  assert.match(root.innerHTML,/PLAYER 2/);
  assert.match(root.innerHTML,/Player 1: A \/ D move/);
  assert.match(root.innerHTML,/Player 2: ← \/ → move/);
  const before=runtime.player2.characterType;
  const other=GAME_CONFIG.playableCharacters.map(c=>c.id).find(id=>id!==before);
  root.listeners.change({target:{dataset:{p2:'characterType'},value:other,name:'',matches:()=>false}});
  assert.equal(runtime.player2.characterType,other);
  root.listeners.change({target:{dataset:{p2:'colour'},value:'gold',name:'',matches:()=>false}});
  assert.equal(runtime.player2.color,'gold');
  root.listeners.click({target:{closest:()=>({dataset:{action:'players'}})}});
  assert.equal(runtime.playerCount,1);
  assert.match(root.innerHTML,/Players: 1/);
  runtime.dispose();
});


test('Expedition Journal shows per-realm progress and unlocks a pod marking on full discovery', () => {
  const { root, runtime, ui } = fixture();
  runtime.profile.journalSpecies = ['reef-crab', 'reef-fish', 'reef-snapper'];
  ui.showJournal();
  assert.ok(root.innerHTML.includes('3/5 · 60%'));
  assert.match(root.innerHTML, /DISCOVER ALL 5 ENTRIES/);
  assert.match(root.innerHTML, /role="progressbar"/);
  runtime.profile.journalSpecies = ['reef-crab', 'reef-fish', 'reef-snapper', 'clownfish', 'coral-warden'];
  ui.showJournal();
  assert.match(root.innerHTML, /Coral Bloom/);
  assert.match(root.innerHTML, /POD MARKING UNLOCKED/);
  assert.match(root.innerHTML, /aria-valuenow="5"/);
});


test('Expedition Journal clarifies that adventure realms are not species habitat claims', () => {
  const { root, runtime, ui } = fixture();
  ui.showJournal();
  assert.match(root.innerHTML, /Realm names are adventure groupings/);
  assert.match(root.innerHTML, /real species may naturally live in different habitats/);
  runtime.dispose();
});


test('Expedition Journal displays the audited Gray snapper record', () => {
  const { root, runtime, ui } = fixture();
  runtime.profile.journalSpecies = ['reef-snapper'];
  ui.showJournal();
  assert.match(root.innerHTML, /Gray snapper/);
  runtime.dispose();
});
