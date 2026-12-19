-- NOS 1.0 - VM & Low-Latency ALSA Stability Rule for WirePlumber / PipeWire
-- Prevents VirtualBox ICH AC97 / HDA audio clock stalls during YouTube seeking
-- and avoids suspend/resume audio glitches.
table.insert(alsa_monitor.rules, {
  matches = {
    {
      { "node.name", "matches", "alsa_output.*" },
    },
  },
  apply_properties = {
    ["session.suspend-timeout-seconds"] = 0,
    ["api.alsa.disable-batch"] = true,
    ["api.alsa.headroom"] = 2048,
    ["api.alsa.period-size"] = 2048,
  },
})
