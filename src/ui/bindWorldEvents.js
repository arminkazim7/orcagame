/**
 * Connects the simulation to the UI through the shared event bus.
 *
 * The world and combat code never hold a UI reference: they announce what happened
 * ('world.entered', 'hud.updated', 'level.completionScreen', 'recovery.required') and this
 * binding turns those announcements into screens. That keeps the dependency one-way
 * (UI -> runtime) and lets the simulation run headless, with no UI object to patch in later.
 *
 * @returns {() => void} Unsubscribes every listener.
 */
export function bindWorldEvents(bus, ui) {
  if (!ui) return () => {};
  const completionScreens = {
    'final-ending': a => ui.showFinalEnding?.({ playerName: a.playerName, ...(a.convergence ? { convergence: true } : {}) }),
    'bonus-victory': a => ui.showBonusVictory?.({ bonusIndex: a.bonusIndex, bossId: a.bossId, playerName: a.playerName }),
    'tide-trial-victory': a => ui.showTideTrialVictory?.({ tier: a.tier, shareCode: a.shareCode, realm: a.realm, playerName: a.playerName }),
    'boss-victory': a => ui.showBossVictory?.({ level: a.level, bossId: a.bossId, playerName: a.playerName }),
    victory: a => ui.showVictory?.({ level: a.level, playerName: a.playerName })
  };
  const unsubscribers = [
    bus.on('world.entered', ({ level, world, difficulty }) => {
      ui.showGameplay?.({ level, world });
      ui.updateHUD?.({ level, world, difficulty });
    }),
    bus.on('hud.updated', hud => ui.updateHUD?.(hud)),
    bus.on('level.completionScreen', screen => completionScreens[screen?.kind]?.(screen)),
    bus.on('recovery.required', () => ui.showRecoveryScreen?.())
  ];
  return () => { for (const off of unsubscribers) off?.(); };
}
