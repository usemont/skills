# Build a scene dispatch envelope. Linux preview.8 renders without the editor panel.
{title: "PICK A CUT", ink: "#F5F3EB", riseMs: 600} as $vars |
{
  commandId: "create-cut-title-1",
  command: {type: "user_intent:programmatic_span.create", request: {
    requestedId: "cut-title",
    placement: {startMs: 0, durationMs: 3000, trackId: "titles", layer: 0},
    capability: {kind: "programmatic.scene", version: 1, state: {
      sourceTsx: $source, variables: $vars,
      frame: {x: 0, y: 0, width: 1920, height: 1080}
    }},
    interaction: {selectable: true, settings: {
      protocolVersion: 1,
      definitions: [
        {setting: {id: "title", valueType: "string", default: $vars.title,
          labelMessageId: "Title", scope: "span"}, valuePointer: "/variables/title"},
        {setting: {id: "ink", valueType: "color", default: $vars.ink,
          labelMessageId: "Ink", scope: "span"}, valuePointer: "/variables/ink"},
        {setting: {id: "riseMs", valueType: "number", default: $vars.riseMs,
          labelMessageId: "Rise (ms)", scope: "span", validation: {min: 200, max: 1200, step: 50}},
          valuePointer: "/variables/riseMs"}
      ],
      panels: [{id: "title-controls", labelMessageId: "Title", title: "Title", children: [
        {kind: "input", settingId: "title", control: "textInput"},
        {kind: "input", settingId: "ink", control: "colorPicker"},
        {kind: "input", settingId: "riseMs", control: "stepSlider"}
      ]}]
    }},
    producer: {kind: "programmatic", id: "mont-templates", version: "1"}
  }}
}
