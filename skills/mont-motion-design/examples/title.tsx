export default defineSpanScene({
  id: "cut-title", width: 1920, height: 1080, durationMs: 3000,
  editPreviewMs: 400,
  variables: {
    title: stringVar("PICK A CUT"),
    ink: colorVar("#F5F3EB"),
    riseMs: numberVar(600, { min: 200, max: 1200, step: 50 })
  },
  computeds: {
    enter: computed.number(() => 1 - Math.pow(1 - Math.min(1, time.ms / vars.riseMs), 3)),
    sweep: computed.number(() => Math.max(0, Math.min(1, (time.ms - 400) / 350)))
  },
  render({ vars, computed }) {
    return <Scene width={1920} height={1080}>
      <Rect id="paper" width={1920} height={1080} fill="#192724" />
      <Group id="lockup" x={0} y={48 * (1 - computed.enter)}
        width={1920} height={1080} opacity={computed.enter}>
        <Text id="headline" x={120} y={438} width={1680} height={180}
          text={vars.title} fontFamily="Space Grotesk" weight="700" size={132}
          color={vars.ink} align="center" />
        <Rect id="rule" x={540} y={610} width={840 * computed.sweep}
          height={12} fill="#C8F27C" />
      </Group>
    </Scene>;
  }
});
