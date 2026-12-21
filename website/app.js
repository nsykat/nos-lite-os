(() => {
  const simWindow = document.getElementById('simWindow');
  const animSelect = document.getElementById('animSelect');
  const toggleWinBtn = document.getElementById('toggleWinBtn');
  const tlMin = document.getElementById('tlMin');
  const tlMax = document.getElementById('tlMax');
  const tlClose = document.getElementById('tlClose');
  const dockRestoreBtn = document.getElementById('dockRestoreBtn');
  const dockSizeRange = document.getElementById('dockSizeRange');
  const dockSizeVal = document.getElementById('dockSizeVal');
  const simDock = document.getElementById('simDock');
  const copyShaBtn = document.getElementById('copyShaBtn');
  const shaText = document.getElementById('shaText');
  const liveNetPill = document.getElementById('liveNetPill');
  const langToggle = document.getElementById('langToggle');
  const langLabel = document.getElementById('langLabel');

  const I18N = {
    en: {
      nav_preview: 'Desktop UI',
      nav_apps: 'Apps',
      nav_arch: '1 GB Engine',
      nav_specs: 'Specs & Keys',
      nav_guide: 'User Guide',
      nav_community: 'Community',
      nav_download: 'Download',
      nav_cta: 'Download ISO',
      hero_pill: 'SOFTOPARKBD \u2022 Debian 12 Bookworm \u2022 64-Bit amd64 \u2022 1 GB RAM Ready',
      hero_title: 'macOS Elegance.<br /><span class="gradient-text">Debian Hyper-Efficiency.</span>',
      hero_subtitle: 'Meet <strong>NOS 1.0</strong> by <strong>SOFTOPARKBD</strong> \u2014 a precision-engineered 64-bit desktop OS crafted with glass-frosted macOS Sonoma visuals, true Genie animations, and a complete developer &amp; office suite that runs smoothly on <strong>1 GB RAM</strong>.',
      hero_btn_dl: 'Get NOS 1.0 on GitHub Releases',
      hero_btn_preview: 'Try Interactive Desktop',
      tele_idle: 'Desktop Idle RAM',
      tele_min: 'Minimum RAM Req.',
      tele_anim: 'Genie & 3D Animations',
      tele_boot: 'Offline Disk Installer',
      prev_eyebrow: 'LIVE EXPERIENCE PREVIEW',
      prev_title: 'Authentic macOS Workflow, Built for Real Work',
      prev_sub: 'Test the interactive <strong>NOS 1.0</strong> simulation below \u2014 minimize the window with live Genie/Scale presets, resize the floating Dock in real time, and switch tabs.',
      ctrl_anim_lbl: 'Minimize Animation:',
      ctrl_toggle_btn: 'Minimize / Restore Window',
      ctrl_dock_lbl: 'Dock Size:',
      apps_eyebrow: 'COMPLETE WORKSTATION OUT OF THE BOX',
      apps_title: 'Everything Pre-Configured. Nothing Bloated.',
      apps_sub: 'Every essential app is installed, tuned for low-memory responsiveness, and styled with WhiteSur macOS squircle icons.',
      b1_badge: 'WORKSPACE & CODE',
      b1_title: 'Google Chrome, VS Code & Google Antigravity',
      b1_desc: 'Pre-tuned with Chrome Memory Saver managed policies, low-footprint VS Code defaults, and native <strong>Google Antigravity</strong> (<code>agy</code> CLI + 1-click Dock launcher) so developers can code and ship immediately even on modest laptops.',
      b2_badge: 'ANIMATIONS & DOCK',
      b2_title: 'True Genie Warp + 5 Modes',
      b2_desc: 'Powered by <strong>Compiz Magic Lamp</strong> with left traffic-light buttons, plus selectable Scale, Curved Fold, Sidekick, Glide 2, and a <strong>1 GB Ultra-Lite Picom</strong> mode \u2014 plus live Dock resizing from Control Center.',
      b3_badge: 'OFFICE & MEDIA',
      b3_title: 'WPS Office + VLC + PipeWire',
      b3_desc: 'Full <strong>WPS Office Suite</strong> (Writer, Spreadsheets, Presentation, PDF) bundled with math/formula symbol fonts, paired with <strong>VLC Media Player</strong>, PipeWire audio, and VA-API GPU video playback.',
      b4_badge: 'SYSTEM CONTROL',
      b4_title: 'All-in-One Monitor & Capture',
      b4_desc: 'Unified live CPU, GPU, RAM/zram, Disk Read/Write, and Network \u2191/\u2193 graphs with top-bar speed meter, frosted Control Center sliders, and a Cmd+Shift+5 Screenshot & 30fps MP4 Screen Recorder.',
      b5_badge: 'GLOBAL INPUT & APPS',
      b5_title: 'EN / \u09ac\u09be\u0982\u09b2\u09be + Software Center',
      b5_desc: 'Instant top-bar switcher for English US, Bangla InScript, Bangla Probhat, and Avro Phonetic, plus graphical Software Center, <code>.deb</code> installer, Bluetooth, and Synaptic.',
      b6_badge: 'ZERO-FRICTION DEPLOYMENT',
      b6_title: 'Offline & Online Hard-Drive Installer',
      b6_desc: 'Test <strong>NOS 1.0</strong> directly from USB or ISO, then click <strong>Install NOS 1.0 to Hard Drive</strong> powered by Calamares with cached BIOS & UEFI GRUB bootloaders for reliable offline installation.',
      arch_eyebrow: '1 GB RAM SURVIVAL ENGINE',
      arch_title: 'Why NOS 1.0 Never Chokes on 1 GB Memory',
      arch_sub: 'Traditional desktop Linux distributions burn 900 MB to 1.4 GB before you even open a browser tab. NOS 1.0 strips away background daemon bloat while stacking four kernel-level memory multipliers:',
      arch_l1: '<strong>Minimal Debian Bookworm Base:</strong> Zero Snapd, zero telemetry bloat, ~230 MB desktop shell idle memory.',
      arch_l2: '<strong>100% <code>zstd</code> zram Compression:</strong> Doubles usable effective memory inside fast RAM before touching disk.',
      arch_l3: '<strong><code>earlyoom</code> Freeze Guard:</strong> Proactively protects Chrome, VS Code, and the desktop shell during extreme memory spikes.',
      arch_l4: '<strong>Auto 2 GB Disk Swapfile:</strong> Automatically provisions swap on installed low-RAM systems (\u2264 2 GB RAM).',
      arch_chart_title: 'Memory Budget Breakdown (1,024 MB Physical + zram)',
      specs_eyebrow: 'TECHNICAL SPECIFICATIONS',
      specs_title: 'System Requirements & Essential Shortcuts',
      specs_hw_title: 'Hardware Requirements',
      th_comp: 'Component',
      th_min: 'Minimum',
      th_rec: 'Recommended',
      td_arch: 'Architecture',
      td_ram: 'Memory (RAM)',
      td_disk: 'Storage',
      td_gpu: 'Graphics',
      td_fw: 'Firmware',
      specs_key_title: 'Productivity Shortcuts',
      sc_spot: 'Spotlight App Search',
      sc_cap: 'Capture & Screen Recorder',
      sc_shot: 'Instant Full Screenshot',
      sc_finder: 'Open Finder (Files)',
      sc_mon: 'All-in-One System Monitor',
      sc_term: 'Open Terminal',
      sc_del: 'Move File to Trash',
      sc_pwr: 'Power / Shut Down Menu',
      dl_eyebrow: 'OFFICIAL GITHUB RELEASE \u2022 SOFTOPARKBD',
      dl_title: 'Download NOS 1.0 (64-bit ISO)',
      dl_sub: 'Hybrid bootable image hosted on GitHub Releases \u2014 ready for VMware, VirtualBox, Rufus, Ventoy, or BalenaEtcher.',
      dl_btn: 'Download from GitHub Releases',
      sha_lbl: 'SHA-256 Checksum',
      copy_sha: 'Copy Hash',
      guide_eyebrow: 'DOCUMENTATION &amp; QUICKSTART',
      guide_title: 'User Guideline',
      guide_sub: 'Everything you need to install, customize, update, and get the best performance out of <strong>NOS 1.0</strong>.',
      g1_title: 'Install or Boot Live',
      g1_desc: 'Flash <code>nos-1.0-amd64.iso</code> with Rufus, Ventoy, or BalenaEtcher (or boot in VirtualBox/VMware). Launch <strong>Install NOS 1.0</strong> to install offline on BIOS or UEFI. Hold <code>Shift</code> or press <code>Esc</code> at boot if you ever need GRUB Recovery Mode.',
      g2_title: 'Keep Updated (OTA)',
      g2_desc: 'NOS notifies you automatically in the top-right <strong>Notification Bell</strong> whenever a new release ships to <code>nos.nsykat.com/apt</code>. Click <strong>Update Now</strong> inside <strong>NOS System Updates</strong> or run:',
      g3_title: 'Apps &amp; .tar.gz Installer',
      g3_desc: 'Open <strong>NOS Software Center</strong> to install or uninstall curated apps (including <strong>Nemo</strong> &amp; <strong>Dolphin</strong> file managers), local <code>.deb</code> packages, and Linux <code>.tar.gz</code> / <code>.tgz</code> / <code>.tar.xz</code> archives with automatic Launchpad shortcuts and 1-click Uninstall.',
      g4_title: 'Wallpapers, Display &amp; Language',
      g4_desc: 'Switch between 4 built-in wallpapers, dock sizes, animations, and default file manager inside <strong>Desktop &amp; Dock Settings</strong>. Change screen resolution with a 15-second Keep/Revert safety check in <strong>Display Settings</strong>, and toggle <strong>English / বাংলা</strong> clock &amp; calendar inside <strong>User Profile</strong>.',
      g5_title: 'Screenshots &amp; Recording',
      g5_desc: 'Press <code>Super + Shift + 5</code> (or click the camera icon on the dock). Screenshots save to <code>~/Pictures/Screenshot</code> and copy to clipboard. 30fps MP4 screen recordings save to <code>~/Videos/Screen Record</code>.',
      g6_title: 'VirtualBox Guest Additions',
      g6_desc: 'For seamless copy/paste, auto screen resize, and Shared Folders inside VirtualBox, mount Guest Additions and run:',
      comm_eyebrow: 'CONNECT &amp; CONTRIBUTE',
      comm_title: 'NOS Community',
      comm_sub: 'Get help, report bugs, request new features, and build the future of lightweight macOS-styled Linux together.',
      c1_title: 'Report Bugs &amp; Request Features',
      c1_desc: 'Found an issue or have an idea for the next OTA update? Open a GitHub Issue and track fixes directly.',
      c1_cta: 'Open GitHub Issues &rarr;',
      c2_title: 'GitHub Repository &amp; Releases',
      c2_desc: 'Star the project, inspect build scripts and themes, follow release notes, or submit a pull request.',
      c2_cta: 'Visit Repository &rarr;',
      c3_title: 'Official Developer Hub',
      c3_desc: 'Explore more tools, updates, announcements, and direct contact info from the SOFTOPARKBD team.',
      c3_cta: 'Visit nsykat.com &rarr;',
      footer_copy: '<strong>NOS 1.0</strong> by <a href="https://nsykat.com" target="_blank" rel="noopener noreferrer" class="footer-org-link">SOFTOPARKBD</a> &mdash; Built on Debian 12 Bookworm (64-bit)',
    },
    bn: {
      nav_preview: '\u09a1\u09c7\u09b8\u09cd\u0995\u099f\u09aa \u09aa\u09cd\u09b0\u09bf\u09ad\u09bf\u0989',
      nav_apps: '\u0985\u09cd\u09af\u09be\u09aa\u09b8\u09ae\u09c2\u09b9',
      nav_arch: '\u09e7 \u099c\u09bf\u09ac\u09bf \u0987\u099e\u09cd\u099c\u09bf\u09a8',
      nav_specs: '\u09a4\u09a5\u09cd\u09af \u0993 \u09b6\u09b0\u09cd\u099f\u0995\u09be\u099f',
      nav_guide: '\u09ac\u09cd\u09af\u09ac\u09b9\u09be\u09b0 \u0997\u09be\u0987\u09a1',
      nav_community: '\u0995\u09ae\u09bf\u0989\u09a8\u09bf\u099f\u09bf',
      nav_download: '\u09a1\u09be\u0989\u09a8\u09b2\u09cb\u09a1',
      nav_cta: 'ISO \u09a1\u09be\u0989\u09a8\u09b2\u09cb\u09a1',
      hero_pill: 'SOFTOPARKBD \u2022 Debian 12 Bookworm \u2022 64-Bit amd64 \u2022 \u09ae\u09be\u09a4\u09cd\u09b0 \u09e7 \u099c\u09bf\u09ac\u09bf \u09b0\u200d\u09cd\u09af\u09be\u09ae \u0989\u09aa\u09af\u09cb\u0997\u09c0',
      hero_title: 'macOS-\u098f\u09b0 \u09b8\u09cc\u09a8\u09cd\u09a6\u09b0\u09cd\u09af\u0964<br /><span class="gradient-text">Debian-\u098f\u09b0 \u09a6\u09cd\u09b0\u09c1\u09a4\u0997\u09a4\u09bf\u0964</span>',
      hero_subtitle: '<strong>SOFTOPARKBD</strong> \u09a8\u09bf\u09b0\u09cd\u09ae\u09bf\u09a4 <strong>NOS 1.0</strong> \u2014 \u09ab\u09cd\u09b0\u09b8\u09cd\u099f\u09c7\u09a1 \u0997\u09cd\u09b2\u09be\u09b8 macOS Sonoma \u09a1\u09bf\u099c\u09be\u0987\u09a8, \u0986\u09b8\u09b2 \u099c\u09bf\u09a8\u09bf (Genie) \u0985\u09cd\u09af\u09be\u09a8\u09bf\u09ae\u09c7\u09b6\u09a8 \u098f\u09ac\u0982 \u09a1\u09c7\u09ad\u09c7\u09b2\u09aa\u09be\u09b0 \u0993 \u0985\u09ab\u09bf\u09b8 \u0985\u09cd\u09af\u09be\u09aa\u09b8\u09b9 \u098f\u09ae\u09a8\u09ad\u09be\u09ac\u09c7 \u09a4\u09c8\u09b0\u09bf \u09af\u09be\u09a4\u09c7 \u09ae\u09be\u09a4\u09cd\u09b0 <strong>\u09e7 \u099c\u09bf\u09ac\u09bf \u09b0\u200d\u09cd\u09af\u09be\u09ae\u09c7\u0993</strong> \u09ae\u09b8\u09c3\u09a3\u09ad\u09be\u09ac\u09c7 \u099a\u09b2\u09c7\u0964',
      hero_btn_dl: 'GitHub Releases \u09a5\u09c7\u0995\u09c7 NOS 1.0 \u09a1\u09be\u0989\u09a8\u09b2\u09cb\u09a1 \u0995\u09b0\u09c1\u09a8',
      hero_btn_preview: '\u0987\u09a8\u09cd\u099f\u09be\u09b0\u0985\u09cd\u09af\u09be\u0995\u09cd\u099f\u09bf\u09ad \u09a1\u09c7\u09b8\u09cd\u0995\u099f\u09aa \u09a6\u09c7\u0996\u09c1\u09a8',
      tele_idle: '\u09a1\u09c7\u09b8\u09cd\u0995\u099f\u09aa \u0986\u0987\u09a1\u09b2 \u09b0\u200d\u09cd\u09af\u09be\u09ae',
      tele_min: '\u09b8\u09b0\u09cd\u09ac\u09a8\u09bf\u09ae\u09cd\u09a8 \u09b0\u200d\u09cd\u09af\u09be\u09ae',
      tele_anim: '\u099c\u09bf\u09a8\u09bf \u0993 3D \u0985\u09cd\u09af\u09be\u09a8\u09bf\u09ae\u09c7\u09b6\u09a8',
      tele_boot: '\u0985\u09ab\u09b2\u09be\u0987\u09a8 \u09a1\u09bf\u09b8\u09cd\u0995 \u0987\u09a8\u09b8\u09cd\u099f\u09b2\u09be\u09b0',
      prev_eyebrow: '\u09b2\u09be\u0987\u09ad \u09a1\u09c7\u09b8\u09cd\u0995\u099f\u09aa \u09aa\u09cd\u09b0\u09bf\u09ad\u09bf\u0989',
      prev_title: '\u0986\u09b8\u09b2 macOS \u0985\u09ad\u09bf\u099c\u09cd\u099e\u09a4\u09be, \u0995\u09be\u099c\u09c7\u09b0 \u099c\u09a8\u09cd\u09af \u09a4\u09c8\u09b0\u09bf',
      prev_sub: '\u09a8\u09bf\u099a\u09c7\u09b0 \u09b2\u09be\u0987\u09ad <strong>NOS 1.0</strong> \u09a1\u09c7\u09ae\u09cb\u09a4\u09c7 \u0989\u0987\u09a8\u09cd\u09a1\u09cb \u09ae\u09bf\u09a8\u09bf\u09ae\u09be\u0987\u099c \u0985\u09cd\u09af\u09be\u09a8\u09bf\u09ae\u09c7\u09b6\u09a8 \u09aa\u09b0\u09bf\u09ac\u09b0\u09cd\u09a4\u09a8 \u0995\u09b0\u09c1\u09a8, \u09a1\u0995 \u09b8\u09be\u0987\u099c \u09b8\u09cd\u09b2\u09be\u0987\u09a1\u09be\u09b0 \u09a6\u09bf\u09df\u09c7 \u099b\u09cb\u099f-\u09ac\u09dc \u0995\u09b0\u09c1\u09a8 \u098f\u09ac\u0982 \u099f\u09cd\u09af\u09be\u09ac \u09ac\u09a6\u09b2\u09c7 \u09a6\u09c7\u0996\u09c1\u09a8\u0964',
      ctrl_anim_lbl: '\u09ae\u09bf\u09a8\u09bf\u09ae\u09be\u0987\u099c \u0985\u09cd\u09af\u09be\u09a8\u09bf\u09ae\u09c7\u09b6\u09a8:',
      ctrl_toggle_btn: '\u0989\u0987\u09a8\u09cd\u09a1\u09cb \u09ae\u09bf\u09a8\u09bf\u09ae\u09be\u0987\u099c / \u09b0\u09bf\u09b8\u09cd\u099f\u09cb\u09b0',
      ctrl_dock_lbl: '\u09a1\u0995 \u09b8\u09be\u0987\u099c:',
      apps_eyebrow: '\u09aa\u09cd\u09b0\u09bf-\u0987\u09a8\u09b8\u09cd\u099f\u09b2\u09cd\u09a1 \u09b8\u09ae\u09cd\u09aa\u09c2\u09b0\u09cd\u09a3 \u0993\u09df\u09be\u09b0\u09cd\u0995\u09b8\u09cd\u099f\u09c7\u09b6\u09a8',
      apps_title: '\u09b8\u09ac \u09aa\u09cd\u09b0\u09df\u09cb\u099c\u09a8\u09c0\u09df \u09b8\u09ab\u099f\u0993\u09df\u09cd\u09af\u09be\u09b0 \u0986\u0997\u09c7 \u09a5\u09c7\u0995\u09c7\u0987 \u09b8\u09c7\u099f\u0986\u09aa \u0995\u09b0\u09be',
      apps_sub: '\u09aa\u09cd\u09b0\u09a4\u09bf\u099f\u09bf \u09aa\u09cd\u09b0\u09df\u09cb\u099c\u09a8\u09c0\u09df \u0985\u09cd\u09af\u09be\u09aa \u09b2\u09cb-\u09b0\u200d\u09cd\u09af\u09be\u09ae\u09c7 \u09a6\u09cd\u09b0\u09c1\u09a4 \u099a\u09b2\u09be\u09b0 \u099c\u09a8\u09cd\u09af \u099f\u09bf\u0989\u09a8 \u0995\u09b0\u09be \u098f\u09ac\u0982 WhiteSur macOS \u0986\u0987\u0995\u09a8 \u09a5\u09bf\u09ae\u09c7 \u09b8\u09be\u099c\u09be\u09a8\u09cb\u0964',
      b1_badge: '\u0995\u09cb\u09a1\u09bf\u0982 \u0993 \u0993\u09df\u09be\u09b0\u09cd\u0995\u09b8\u09cd\u09aa\u09c7\u09b8',
      b1_title: 'Google Chrome, VS Code \u0993 Google Antigravity',
      b1_desc: 'Chrome Memory Saver, \u09b9\u09be\u09b2\u0995\u09be VS Code \u09b8\u09c7\u099f\u09bf\u0982\u09b8 \u098f\u09ac\u0982 <strong>Google Antigravity</strong> (<code>agy</code> CLI + \u09e7-\u0995\u09cd\u09b2\u09bf\u0995 \u09b2\u099e\u09cd\u099a\u09be\u09b0) \u0986\u0997\u09c7 \u09a5\u09c7\u0995\u09c7\u0987 \u09af\u09c1\u0995\u09cd\u09a4, \u09af\u09be\u09a4\u09c7 \u0995\u09ae \u09b0\u200d\u09cd\u09af\u09be\u09ae\u09c7\u09b0 \u09b2\u09cd\u09af\u09be\u09aa\u099f\u09aa\u09c7\u0993 \u09a6\u09cd\u09b0\u09c1\u09a4 \u0995\u09be\u099c \u0995\u09b0\u09be \u09af\u09be\u09df\u0964',
      b2_badge: '\u0985\u09cd\u09af\u09be\u09a8\u09bf\u09ae\u09c7\u09b6\u09a8 \u0993 \u09a1\u0995',
      b2_title: '\u0986\u09b8\u09b2 Genie \u0985\u09cd\u09af\u09be\u09a8\u09bf\u09ae\u09c7\u09b6\u09a8 + \u09eb\u099f\u09bf \u09ae\u09cb\u09a1',
      b2_desc: '<strong>Compiz Magic Lamp</strong> \u099c\u09bf\u09a8\u09bf \u0987\u09ab\u09c7\u0995\u09cd\u099f \u0993 macOS \u099f\u09cd\u09b0\u09be\u09ab\u09bf\u0995-\u09b2\u09be\u0987\u099f \u09ac\u09be\u099f\u09a8 \u099b\u09be\u09dc\u09be\u0993 \u09b0\u09df\u09c7\u099b\u09c7 Scale, Curved Fold, Sidekick, Glide 2 \u098f\u09ac\u0982 <strong>1 GB Ultra-Lite</strong> \u09ae\u09cb\u09a1 \u2014 \u09b8\u09be\u09a5\u09c7 \u09b2\u09be\u0987\u09ad \u09a1\u0995 \u09b0\u09bf\u09b8\u09be\u0987\u099c\u09bf\u0982\u0964',
      b3_badge: '\u0985\u09ab\u09bf\u09b8 \u0993 \u09ae\u09bf\u09a1\u09bf\u09df\u09be',
      b3_title: 'WPS Office + VLC + PipeWire',
      b3_desc: '\u09b8\u09ae\u09cd\u09aa\u09c2\u09b0\u09cd\u09a3 <strong>WPS Office Suite</strong> (Writer, Spreadsheets, Presentation, PDF) \u09ab\u09b0\u09cd\u09ae\u09c1\u09b2\u09be/\u09b8\u09bf\u09ae\u09cd\u09ac\u09b2 \u09ab\u09a8\u09cd\u099f\u09b8\u09b9 \u09aa\u09cd\u09b0\u09bf-\u0987\u09a8\u09b8\u09cd\u099f\u09b2\u09cd\u09a1, \u09b8\u09be\u09a5\u09c7 <strong>VLC Media Player</strong> \u098f\u09ac\u0982 \u09b8\u09cd\u09ae\u09c1\u09a5 \u09ad\u09bf\u09a1\u09bf\u0993 \u09aa\u09cd\u09b2\u09c7\u09ac\u09cd\u09af\u09be\u0995\u0964',
      b4_badge: '\u09b8\u09bf\u09b8\u09cd\u099f\u09c7\u09ae \u0995\u09a8\u09cd\u099f\u09cd\u09b0\u09cb\u09b2',
      b4_title: '\u0985\u09b2-\u0987\u09a8-\u0993\u09df\u09be\u09a8 \u09ae\u09a8\u09bf\u099f\u09b0 \u0993 \u09b8\u09cd\u0995\u09cd\u09b0\u09bf\u09a8 \u09b0\u09c7\u0995\u09b0\u09cd\u09a1\u09be\u09b0',
      b4_desc: '\u098f\u0995\u0987 \u0989\u0987\u09a8\u09cd\u09a1\u09cb\u09a4\u09c7 CPU, GPU, RAM/zram, Disk \u098f\u09ac\u0982 \u09b2\u09be\u0987\u09ad \u09a8\u09c7\u099f\u0993\u09df\u09be\u09b0\u09cd\u0995 &uarr;/&darr; \u09b8\u09cd\u09aa\u09bf\u09a1 \u0997\u09cd\u09b0\u09be\u09ab, \u0995\u09a8\u09cd\u099f\u09cd\u09b0\u09cb\u09b2 \u09b8\u09c7\u09a8\u09cd\u099f\u09be\u09b0 \u098f\u09ac\u0982 \u0985\u09a1\u09bf\u0993\u09b8\u09b9 Cmd+Shift+5 \u09b8\u09cd\u0995\u09cd\u09b0\u09bf\u09a8\u09b6\u099f \u0993 30fps MP4 \u09b0\u09c7\u0995\u09b0\u09cd\u09a1\u09be\u09b0\u0964',
      b5_badge: '\u09ac\u09be\u0982\u09b2\u09be \u0987\u09a8\u09aa\u09c1\u099f \u0993 \u0985\u09cd\u09af\u09be\u09aa \u09b8\u09cd\u099f\u09cb\u09b0',
      b5_title: 'EN / \u09ac\u09be\u0982\u09b2\u09be \u0995\u09bf\u09ac\u09cb\u09b0\u09cd\u09a1 \u0993 \u09b8\u09ab\u099f\u0993\u09df\u09cd\u09af\u09be\u09b0 \u09b8\u09c7\u09a8\u09cd\u099f\u09be\u09b0',
      b5_desc: '\u099f\u09aa \u09ac\u09be\u09b0 \u09a5\u09c7\u0995\u09c7\u0987 English US, \u09ac\u09be\u0982\u09b2\u09be InScript, \u09aa\u09cd\u09b0\u09ad\u09be\u09a4 \u098f\u09ac\u0982 \u0985\u09ad\u09cd\u09b0 (Avro Phonetic) \u09ac\u09a6\u09b2\u09be\u09a8; \u09b8\u09be\u09a5\u09c7 \u09b0\u09df\u09c7\u099b\u09c7 \u0997\u09cd\u09b0\u09be\u09ab\u09bf\u0995\u09cd\u09af\u09be\u09b2 \u09b8\u09ab\u099f\u0993\u09df\u09cd\u09af\u09be\u09b0 \u09b8\u09c7\u09a8\u09cd\u099f\u09be\u09b0, <code>.deb</code> \u0987\u09a8\u09b8\u09cd\u099f\u09b2\u09be\u09b0 \u0993 \u09ac\u09cd\u09b2\u09c1\u099f\u09c1\u09a5\u0964',
      b6_badge: '\u09b8\u09b9\u099c \u0987\u09a8\u09b8\u09cd\u099f\u09b2\u09c7\u09b6\u09a8',
      b6_title: '\u0985\u09ab\u09b2\u09be\u0987\u09a8 \u0993 \u0985\u09a8\u09b2\u09be\u0987\u09a8 \u09b9\u09be\u09b0\u09cd\u09a1-\u09a1\u09cd\u09b0\u09be\u0987\u09ad \u0987\u09a8\u09b8\u09cd\u099f\u09b2\u09be\u09b0',
      b6_desc: 'USB \u09ac\u09be ISO \u09a5\u09c7\u0995\u09c7 \u09b2\u09be\u0987\u09ad \u099a\u09be\u09b2\u09bf\u09df\u09c7 \u09a6\u09c7\u0996\u09c1\u09a8, \u09a4\u09be\u09b0\u09aa\u09b0 \u0987\u09a8\u09cd\u099f\u09be\u09b0\u09a8\u09c7\u099f \u099b\u09be\u09dc\u09be\u0987 <strong>Install NOS 1.0 to Hard Drive</strong> \u09a6\u09bf\u09df\u09c7 BIOS \u09ac\u09be UEFI \u09aa\u09bf\u09b8\u09bf\u09a4\u09c7 \u09b8\u09b9\u099c\u09c7\u0987 \u09b8\u09cd\u09a5\u09be\u09df\u09c0\u09ad\u09be\u09ac\u09c7 \u0987\u09a8\u09b8\u09cd\u099f\u09b2 \u0995\u09b0\u09c1\u09a8\u0964',
      arch_eyebrow: '\u09e7 \u099c\u09bf\u09ac\u09bf \u09b0\u200d\u09cd\u09af\u09be\u09ae \u09b8\u09be\u09b0\u09cd\u09ad\u09be\u0987\u09ad\u09be\u09b2 \u0987\u099e\u09cd\u099c\u09bf\u09a8',
      arch_title: '\u09ae\u09be\u09a4\u09cd\u09b0 \u09e7 \u099c\u09bf\u09ac\u09bf \u09b0\u200d\u09cd\u09af\u09be\u09ae\u09c7\u0993 NOS 1.0 \u0995\u09c7\u09a8 \u09b9\u09cd\u09af\u09be\u0982 \u0995\u09b0\u09c7 \u09a8\u09be',
      arch_sub: '\u09b8\u09be\u09a7\u09be\u09b0\u09a3 \u09a1\u09c7\u09b8\u09cd\u0995\u099f\u09aa \u0993\u098f\u09b8 \u09b6\u09c1\u09b0\u09c1\u09a4\u09c7\u0987 \u09e7 \u099c\u09bf\u09ac\u09bf \u09b0\u200d\u09cd\u09af\u09be\u09ae \u0996\u09b0\u099a \u0995\u09b0\u09c7 \u09ab\u09c7\u09b2\u09c7\u0964 NOS 1.0 \u0985\u09aa\u09cd\u09b0\u09df\u09cb\u099c\u09a8\u09c0\u09df \u09b8\u09be\u09b0\u09cd\u09ad\u09bf\u09b8 \u09ac\u09be\u09a6 \u09a6\u09bf\u09df\u09c7 \u09ea\u099f\u09bf \u0995\u09be\u09b0\u09cd\u09a8\u09c7\u09b2-\u09b2\u09c7\u09ad\u09c7\u09b2 \u09ae\u09c7\u09ae\u09cb\u09b0\u09bf \u099f\u09c7\u0995\u09a8\u09cb\u09b2\u099c\u09bf \u098f\u0995\u09b8\u09be\u09a5\u09c7 \u09ac\u09cd\u09af\u09ac\u09b9\u09be\u09b0 \u0995\u09b0\u09c7:',
      arch_l1: '<strong>\u09b9\u09be\u09b2\u0995\u09be Debian Bookworm \u09ac\u09c7\u09b8:</strong> \u0995\u09cb\u09a8\u09cb Snapd \u09ac\u09be \u09ad\u09be\u09b0\u09c0 \u09ac\u09cd\u09af\u09be\u0995\u0997\u09cd\u09b0\u09be\u0989\u09a8\u09cd\u09a1 \u09ac\u09cd\u09b2\u09cb\u099f \u09a8\u09c7\u0987 (~\u09e8\u09e9\u09e6 \u098f\u09ae\u09ac\u09bf \u0986\u0987\u09a1\u09b2 \u09b0\u200d\u09cd\u09af\u09be\u09ae)\u0964',
      arch_l2: '<strong>\u09e7\u09e6\u09e6% <code>zstd</code> zram \u0995\u09ae\u09cd\u09aa\u09cd\u09b0\u09c7\u09b6\u09a8:</strong> \u09b0\u200d\u09cd\u09af\u09be\u09ae\u09c7\u09b0 \u09ad\u09c7\u09a4\u09b0\u09c7\u0987 \u09a1\u09c7\u099f\u09be \u0995\u09ae\u09aa\u09cd\u09b0\u09c7\u09b8 \u0995\u09b0\u09c7 \u0995\u09be\u09b0\u09cd\u09af\u0995\u09cd\u09b7\u09ae \u09ae\u09c7\u09ae\u09cb\u09b0\u09bf \u09a6\u09cd\u09ac\u09bf\u0997\u09c1\u09a3 \u0995\u09b0\u09c7\u0964',
      arch_l3: '<strong><code>earlyoom</code> \u09ab\u09cd\u09b0\u09bf\u099c \u09aa\u09cd\u09b0\u09cb\u099f\u09c7\u0995\u09b6\u09a8:</strong> \u09ae\u09c7\u09ae\u09cb\u09b0\u09bf \u09aa\u09c2\u09b0\u09cd\u09a3 \u09b9\u09b2\u09c7 \u09b8\u09bf\u09b8\u09cd\u099f\u09c7\u09ae \u09ab\u09cd\u09b0\u09bf\u099c \u09b9\u0993\u09df\u09be \u09a5\u09c7\u0995\u09c7 \u09ac\u09cd\u09b0\u09be\u0989\u099c\u09be\u09b0 \u0993 \u09a1\u09c7\u09b8\u09cd\u0995\u099f\u09aa\u0995\u09c7 \u09b0\u0995\u09cd\u09b7\u09be \u0995\u09b0\u09c7\u0964',
      arch_l4: '<strong>\u0985\u099f\u09cb \u09e8 \u099c\u09bf\u09ac\u09bf \u09b8\u09cb\u09df\u09be\u09aa\u09ab\u09be\u0987\u09b2:</strong> \u09b9\u09be\u09b0\u09cd\u09a1-\u09a1\u09bf\u09b8\u09cd\u0995\u09c7 \u0987\u09a8\u09b8\u09cd\u099f\u09b2 \u0995\u09b0\u09be\u09b0 \u09aa\u09b0 \u0995\u09ae \u09b0\u200d\u09cd\u09af\u09be\u09ae \u09aa\u09bf\u09b8\u09bf\u09a4\u09c7 \u09b8\u09cd\u09ac\u09df\u0982\u0995\u09cd\u09b0\u09bf\u09df\u09ad\u09be\u09ac\u09c7 \u09b8\u09cb\u09df\u09be\u09aa \u09a4\u09c8\u09b0\u09bf \u0995\u09b0\u09c7\u0964',
      arch_chart_title: '\u09ae\u09c7\u09ae\u09cb\u09b0\u09bf \u09ac\u09a3\u09cd\u099f\u09a8 (\u09e7,\u09e6\u09e8\u09ea \u098f\u09ae\u09ac\u09bf \u09b0\u200d\u09cd\u09af\u09be\u09ae + zram)',
      specs_eyebrow: '\u09b8\u09bf\u09b8\u09cd\u099f\u09c7\u09ae \u09a4\u09a5\u09cd\u09af',
      specs_title: '\u09b9\u09be\u09b0\u09cd\u09a1\u0993\u09df\u09cd\u09af\u09be\u09b0 \u09b0\u09bf\u0995\u09cb\u09df\u09be\u09b0\u09ae\u09c7\u09a8\u09cd\u099f \u0993 \u099c\u09b0\u09c1\u09b0\u09bf \u09b6\u09b0\u09cd\u099f\u0995\u09be\u099f',
      specs_hw_title: '\u09b9\u09be\u09b0\u09cd\u09a1\u0993\u09df\u09cd\u09af\u09be\u09b0 \u09b0\u09bf\u0995\u09cb\u09df\u09be\u09b0\u09ae\u09c7\u09a8\u09cd\u099f',
      th_comp: '\u0985\u0982\u09b6',
      th_min: '\u09b8\u09b0\u09cd\u09ac\u09a8\u09bf\u09ae\u09cd\u09a8',
      th_rec: '\u09b8\u09c1\u09aa\u09be\u09b0\u09bf\u09b6\u0995\u09c3\u09a4',
      td_arch: '\u0986\u09b0\u09cd\u0995\u09bf\u099f\u09c7\u0995\u099a\u09be\u09b0',
      td_ram: '\u09ae\u09c7\u09ae\u09cb\u09b0\u09bf (RAM)',
      td_disk: '\u09b8\u09cd\u099f\u09cb\u09b0\u09c7\u099c',
      td_gpu: '\u0997\u09cd\u09b0\u09be\u09ab\u09bf\u0995\u09cd\u09b8',
      td_fw: '\u09ab\u09be\u09b0\u09cd\u09ae\u0993\u09df\u09cd\u09af\u09be\u09b0',
      specs_key_title: '\u0995\u09bf\u09ac\u09cb\u09b0\u09cd\u09a1 \u09b6\u09b0\u09cd\u099f\u0995\u09be\u099f\u09b8\u09ae\u09c2\u09b9',
      sc_spot: '\u09b8\u09cd\u09aa\u099f\u09b2\u09be\u0987\u099f \u0985\u09cd\u09af\u09be\u09aa \u09b8\u09be\u09b0\u09cd\u099a',
      sc_cap: '\u09b8\u09cd\u0995\u09cd\u09b0\u09bf\u09a8\u09b6\u099f \u0993 \u09b8\u09cd\u0995\u09cd\u09b0\u09bf\u09a8 \u09b0\u09c7\u0995\u09b0\u09cd\u09a1\u09be\u09b0',
      sc_shot: '\u09a4\u09be\u09ce\u0995\u09cd\u09b7\u09a3\u09bf\u0995 \u09ab\u09c1\u09b2 \u09b8\u09cd\u0995\u09cd\u09b0\u09bf\u09a8\u09b6\u099f',
      sc_finder: '\u09ab\u09be\u0987\u09a8\u09cd\u09a1\u09be\u09b0 (\u09ab\u09be\u0987\u09b2 \u09ae\u09cd\u09af\u09be\u09a8\u09c7\u099c\u09be\u09b0)',
      sc_mon: '\u0985\u09b2-\u0987\u09a8-\u0993\u09df\u09be\u09a8 \u09b8\u09bf\u09b8\u09cd\u099f\u09c7\u09ae \u09ae\u09a8\u09bf\u099f\u09b0',
      sc_term: '\u099f\u09be\u09b0\u09cd\u09ae\u09bf\u09a8\u09be\u09b2 \u0993\u09aa\u09c7\u09a8',
      sc_del: '\u09ab\u09be\u0987\u09b2 \u099f\u09cd\u09b0\u09cd\u09af\u09be\u09b6\u09c7 \u09aa\u09be\u09a0\u09be\u09a8',
      sc_pwr: '\u09aa\u09be\u0993\u09df\u09be\u09b0 / \u09b6\u09be\u099f \u09a1\u09be\u0989\u09a8 \u09ae\u09c7\u09a8\u09c1',
      dl_eyebrow: '\u0985\u09ab\u09bf\u09b8\u09bf\u09df\u09be\u09b2 \u0997\u09bf\u099f\u09b9\u09be\u09ac \u09b0\u09bf\u09b2\u09bf\u099c \u2022 SOFTOPARKBD',
      dl_title: 'NOS 1.0 \u09a1\u09be\u0989\u09a8\u09b2\u09cb\u09a1 \u0995\u09b0\u09c1\u09a8 (64-bit ISO)',
      dl_sub: 'GitHub Releases-\u098f \u09b9\u09cb\u09b8\u09cd\u099f \u0995\u09b0\u09be \u09b9\u09be\u0987\u09ac\u09cd\u09b0\u09bf\u09a1 \u09ac\u09c1\u099f\u09c7\u09ac\u09b2 \u0987\u09ae\u09c7\u099c \u2014 VMware, VirtualBox, Rufus \u09ac\u09be Ventoy-\u098f\u09b0 \u099c\u09a8\u09cd\u09af \u09aa\u09cd\u09b0\u09b8\u09cd\u09a4\u09c1\u09a4\u0964',
      dl_btn: 'GitHub Releases \u09a5\u09c7\u0995\u09c7 \u09a1\u09be\u0989\u09a8\u09b2\u09cb\u09a1 \u0995\u09b0\u09c1\u09a8',
      sha_lbl: 'SHA-256 \u099a\u09c7\u0995\u09b8\u09be\u09ae',
      copy_sha: '\u09b9\u09cd\u09af\u09be\u09b6 \u0995\u09aa\u09bf \u0995\u09b0\u09c1\u09a8',
      guide_eyebrow: 'ডকুমেন্টেশন ও কুইকস্টার্ট',
      guide_title: 'ব্যবহার নির্দেশিকা (User Guide)',
      guide_sub: '<strong>NOS 1.0</strong> ইনস্টল, কাস্টমাইজ এবং আপডেট করার সম্পূর্ণ সহজ গাইড।',
      g1_title: 'ইনস্টল বা লাইভ বুট',
      g1_desc: 'Rufus, Ventoy বা BalenaEtcher দিয়ে <code>nos-1.0-amd64.iso</code> বুট করুন (অথবা VirtualBox/VMware-এ চালান)। <strong>Install NOS 1.0</strong> দিয়ে অফলাইনে BIOS বা UEFI পিসিতে ইনস্টল করুন। Recovery Mode-এর জন্য বুটের সময় <code>Shift</code> বা <code>Esc</code> চাপুন।',
      g2_title: 'নিয়মিত আপডেট (OTA)',
      g2_desc: '<code>nos.nsykat.com/apt</code>-এ নতুন আপডেট এলেই উপরের ডানদিকের <strong>Notification Bell</strong>-এ নোটিফিকেশন পাবেন। <strong>NOS System Updates</strong> থেকে <strong>Update Now</strong> চাপুন অথবা চালান:',
      g3_title: 'অ্যাপস ও .tar.gz ইনস্টলার',
      g3_desc: '<strong>NOS Software Center</strong> থেকে <strong>Nemo</strong>, <strong>Dolphin</strong> সহ যেকোনো অ্যাপ, লোকাল <code>.deb</code> এবং <code>.tar.gz</code> / <code>.tgz</code> / <code>.tar.xz</code> অ্যাপ ১-ক্লিকে ইনস্টল ও আনইনস্টল করুন।',
      g4_title: 'ওয়ালপেপার, ডিসপ্লে ও ভাষা',
      g4_desc: '<strong>Desktop &amp; Dock Settings</strong> থেকে ৪টি ওয়ালপেপার, ডক সাইজ ও ফাইল ম্যানেজার বদলান। <strong>Display Settings</strong>-এ ১৫-সেকেন্ড রিভার্ট সেফটিসহ রেজোলিউশন পরিবর্তন করুন এবং <strong>User Profile</strong> থেকে <strong>English / বাংলা</strong> ঘড়ি চালু করুন।',
      g5_title: 'স্ক্রিনশট ও স্ক্রিন রেকর্ড',
      g5_desc: '<code>Super + Shift + 5</code> চাপুন। স্ক্রিনশট সেভ হয় <code>~/Pictures/Screenshot</code>-এ এবং ৩০fps MP4 রেকর্ডিং সেভ হয় <code>~/Videos/Screen Record</code>-এ।',
      g6_title: 'VirtualBox গেস্ট অ্যাডিশনস',
      g6_desc: 'কপি/পেস্ট, অটো-রিসাইজ ও শেয়ার্ড ফোল্ডারের জন্য VirtualBox-এ Guest Additions মাউন্ট করে চালান:',
      comm_eyebrow: 'যুক্ত হোন ও অবদান রাখুন',
      comm_title: 'NOS কমিউনিটি',
      comm_sub: 'সাহায্য নিন, বাগ রিপোর্ট করুন, নতুন ফিচারের পরামর্শ দিন এবং NOS আরও উন্নত করতে যুক্ত হোন।',
      c1_title: 'বাগ রিপোর্ট ও ফিচার রিকোয়েস্ট',
      c1_desc: 'কোনো সমস্যা পেলে বা নতুন আইডিয়া থাকলে GitHub Issue খুলুন এবং আপডেট ট্র্যাক করুন।',
      c1_cta: 'GitHub Issues খুলুন &rarr;',
      c2_title: 'GitHub রিপোজিটরি ও রিলিজ',
      c2_desc: 'প্রজেক্টে স্টার দিন, সোর্স কোড ও রিলিজ নোট দেখুন অথবা কন্ট্রিবিউট করুন।',
      c2_cta: 'রিপোজিটরি দেখুন &rarr;',
      c3_title: 'SOFTOPARKBD ডেভেলপার হাব',
      c3_desc: 'SOFTOPARKBD-এর আরও প্রজেক্ট, ঘোষণা এবং সরাসরি যোগাযোগের তথ্য দেখুন।',
      c3_cta: 'nsykat.com ভিজিট করুন &rarr;',
      footer_copy: '<strong>NOS 1.0</strong> \u09a8\u09bf\u09b0\u09cd\u09ae\u09be\u09a4\u09be <a href="https://nsykat.com" target="_blank" rel="noopener noreferrer" class="footer-org-link">SOFTOPARKBD</a> &mdash; Debian 12 Bookworm (64-bit)-\u098f\u09b0 \u0993\u09aa\u09b0 \u09a8\u09bf\u09b0\u09cd\u09ae\u09bf\u09a4',
    }
  };

  let currentLang = localStorage.getItem('nos_lang') || 'en';

  const applyLang = (lang) => {
    currentLang = lang === 'bn' ? 'bn' : 'en';
    localStorage.setItem('nos_lang', currentLang);
    document.documentElement.lang = currentLang;
    const dict = I18N[currentLang];
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.getAttribute('data-i18n');
      if (dict[key]) {
        el.innerHTML = dict[key];
      }
    });
    if (langLabel) {
      langLabel.textContent = currentLang === 'en' ? '\u09ac\u09be\u0982\u09b2\u09be / EN' : 'EN / \u09ac\u09be\u0982\u09b2\u09be';
    }
  };

  langToggle?.addEventListener('click', () => {
    applyLang(currentLang === 'en' ? 'bn' : 'en');
  });

  applyLang(currentLang);

  let isMinimized = false;
  const ALL_ANIM_CLASSES = [
    'minimized-genie', 'minimized-scale', 'minimized-fold', 'minimized-sidekick',
    'restore-genie', 'restore-scale', 'restore-fold', 'restore-sidekick',
  ];

  const setMinimized = (state) => {
    const mode = animSelect.value;
    simWindow.classList.remove(...ALL_ANIM_CLASSES);
    void simWindow.offsetWidth;
    isMinimized = state;
    if (state) {
      simWindow.classList.add(`minimized-${mode}`);
    } else {
      simWindow.classList.add(`restore-${mode}`);
    }
  };

  toggleWinBtn?.addEventListener('click', () => setMinimized(!isMinimized));
  tlMin?.addEventListener('click', () => setMinimized(true));
  tlClose?.addEventListener('click', () => setMinimized(true));
  dockRestoreBtn?.addEventListener('click', () => setMinimized(!isMinimized));
  tlMax?.addEventListener('click', () => simWindow.classList.toggle('maximized'));

  animSelect?.addEventListener('change', () => {
    setMinimized(true);
    setTimeout(() => setMinimized(false), 620);
  });

  dockSizeRange?.addEventListener('input', (e) => {
    const px = e.target.value;
    dockSizeVal.textContent = `${px} px`;
    simDock.style.setProperty('--icon-size', `${px}px`);
  });

  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
      document.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(`tab-${btn.dataset.tab}`)?.classList.add('active');
    });
  });

  setInterval(() => {
    if (!liveNetPill) return;
    const down = (1.1 + Math.random() * 1.4).toFixed(1);
    const up = Math.floor(140 + Math.random() * 180);
    liveNetPill.innerHTML = `&darr; ${down} MB/s &uarr; ${up} KB/s`;
  }, 1800);

  copyShaBtn?.addEventListener('click', async () => {
    const hash = shaText?.textContent?.trim() || '';
    try {
      await navigator.clipboard.writeText(hash);
      copyShaBtn.textContent = currentLang === 'bn' ? '\u0995\u09aa\u09bf \u09b9\u09df\u09c7\u099b\u09c7!' : 'Copied!';
      setTimeout(() => {
        copyShaBtn.textContent = I18N[currentLang].copy_sha;
      }, 2000);
    } catch {
      copyShaBtn.textContent = 'Ctrl+C';
    }
  });

  // Auto-sync latest ISO SHA-256 & size when hosted via HTTP/HTTPS (GitHub Pages / nsykat.com)
  if (location.protocol.startsWith('http')) {
    fetch(`release.json?t=${Date.now()}`, { cache: 'no-store' })
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (data?.sha256 && shaText) shaText.textContent = data.sha256;
      })
      .catch(() => {});
  }

  // 1. Interactive Neural Circuit Particle Canvas
  const techCanvas = document.getElementById('techCanvas');
  if (techCanvas) {
    const ctx = techCanvas.getContext('2d');
    const mouse = { x: -999, y: -999 };
    let w = 0;
    let h = 0;
    const nodes = [];
    const NODE_COUNT = 54;

    const resize = () => {
      w = techCanvas.width = window.innerWidth;
      h = techCanvas.height = window.innerHeight;
    };
    resize();
    window.addEventListener('resize', resize);
    window.addEventListener('mousemove', (e) => {
      mouse.x = e.clientX;
      mouse.y = e.clientY;
    });

    for (let i = 0; i < NODE_COUNT; i++) {
      nodes.push({
        x: Math.random() * w,
        y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.48,
        vy: (Math.random() - 0.5) * 0.48,
        r: 1.4 + Math.random() * 1.8,
      });
    }

    const drawTech = () => {
      ctx.clearRect(0, 0, w, h);
      for (let i = 0; i < nodes.length; i++) {
        const a = nodes[i];
        a.x += a.vx;
        a.y += a.vy;
        if (a.x < 0 || a.x > w) a.vx *= -1;
        if (a.y < 0 || a.y > h) a.vy *= -1;

        ctx.beginPath();
        ctx.arc(a.x, a.y, a.r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(56, 189, 248, 0.55)';
        ctx.fill();

        for (let j = i + 1; j < nodes.length; j++) {
          const b = nodes[j];
          const dx = a.x - b.x;
          const dy = a.y - b.y;
          const dist = Math.hypot(dx, dy);
          if (dist < 135) {
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.strokeStyle = `rgba(56, 189, 248, ${(1 - dist / 135) * 0.16})`;
            ctx.lineWidth = 1;
            ctx.stroke();
          }
        }

        const md = Math.hypot(a.x - mouse.x, a.y - mouse.y);
        if (md < 160) {
          ctx.beginPath();
          ctx.moveTo(a.x, a.y);
          ctx.lineTo(mouse.x, mouse.y);
          ctx.strokeStyle = `rgba(129, 140, 248, ${(1 - md / 160) * 0.35})`;
          ctx.lineWidth = 1.1;
          ctx.stroke();
        }
      }
      requestAnimationFrame(drawTech);
    };
    requestAnimationFrame(drawTech);
  }

  // 2. Live Boot / Kernel Telemetry Ticker
  const bootTickerText = document.getElementById('bootTickerText');
  const TICKER_MSGS = {
    en: [
      '[OK] zram zstd 100% active \u2022 ~230 MB idle shell',
      '[OK] Compiz Magic Lamp (macOS Genie) 60fps compositor online',
      '[OK] PipeWire audio + VA-API GPU acceleration ready',
      '[OK] Chrome, VS Code, Antigravity, WPS Office & VLC pre-staged',
      '[OK] Calamares BIOS + UEFI offline disk installer armed',
    ],
    bn: [
      '[OK] zram zstd \u09e7\u09e6\u09e6% \u09b8\u0995\u09cd\u09b0\u09bf\u09df \u2022 ~\u09e8\u09e9\u09e6 \u098f\u09ae\u09ac\u09bf \u0986\u0987\u09a1\u09b2 \u09b0\u200d\u09cd\u09af\u09be\u09ae',
      '[OK] Compiz Magic Lamp (macOS \u099c\u09bf\u09a8\u09bf) \u09e6\u09ec\u09e6fps \u099a\u09be\u09b2\u09c1',
      '[OK] PipeWire \u0985\u09a1\u09bf\u0993 \u0993 GPU \u0985\u09cd\u09af\u09be\u0995\u09cd\u09b8\u09c7\u09b2\u09be\u09b0\u09c7\u09b6\u09a8 \u09aa\u09cd\u09b0\u09b8\u09cd\u09a4\u09c1\u09a4',
      '[OK] Chrome, VS Code, Antigravity, WPS Office \u0993 VLC \u09b8\u09c7\u099f\u0986\u09aa \u09b8\u09ae\u09cd\u09aa\u09a8\u09cd\u09a8',
      '[OK] Calamares BIOS + UEFI \u0985\u09ab\u09b2\u09be\u0987\u09a8 \u0987\u09a8\u09b8\u09cd\u099f\u09b2\u09be\u09b0 \u09aa\u09cd\u09b0\u09b8\u09cd\u09a4\u09c1\u09a4',
    ],
  };
  let tickerIdx = 0;
  setInterval(() => {
    if (!bootTickerText) return;
    const msgs = TICKER_MSGS[currentLang] || TICKER_MSGS.en;
    tickerIdx = (tickerIdx + 1) % msgs.length;
    bootTickerText.style.opacity = '0';
    setTimeout(() => {
      bootTickerText.textContent = msgs[tickerIdx];
      bootTickerText.style.opacity = '1';
    }, 220);
  }, 2800);

  // 3. Live System Monitor Sparkline Waveforms inside Preview Window
  const monCanvas = document.getElementById('monSparkCanvas');
  const simCpuVal = document.getElementById('simCpuVal');
  const simNetVal = document.getElementById('simNetVal');
  if (monCanvas) {
    const mctx = monCanvas.getContext('2d');
    const pts1 = Array.from({ length: 42 }, () => 14 + Math.random() * 18);
    const pts2 = Array.from({ length: 42 }, () => 26 + Math.random() * 28);
    const renderSpark = () => {
      const cw = monCanvas.width;
      const ch = monCanvas.height;
      mctx.clearRect(0, 0, cw, ch);
      mctx.strokeStyle = 'rgba(255,255,255,0.06)';
      mctx.lineWidth = 1;
      [0.25, 0.5, 0.75].forEach((f) => {
        mctx.beginPath();
        mctx.moveTo(0, ch * f);
        mctx.lineTo(cw, ch * f);
        mctx.stroke();
      });

      const drawWave = (arr, color, fill) => {
        const step = cw / (arr.length - 1);
        mctx.beginPath();
        arr.forEach((v, idx) => {
          const x = idx * step;
          const y = ch - 4 - (v / 100) * (ch - 10);
          if (idx === 0) mctx.moveTo(x, y);
          else mctx.lineTo(x, y);
        });
        mctx.strokeStyle = color;
        mctx.lineWidth = 2;
        mctx.stroke();
        mctx.lineTo(cw, ch);
        mctx.lineTo(0, ch);
        mctx.closePath();
        mctx.fillStyle = fill;
        mctx.fill();
      };

      drawWave(pts2, '#38bdf8', 'rgba(56, 189, 248, 0.18)');
      drawWave(pts1, '#a78bfa', 'rgba(167, 139, 250, 0.16)');
    };

    renderSpark();
    setInterval(() => {
      const cpu = +(5 + Math.random() * 10).toFixed(1);
      const down = (1.1 + Math.random() * 1.6).toFixed(1);
      const up = Math.floor(150 + Math.random() * 170);
      pts1.push(cpu * 3.2);
      pts1.shift();
      pts2.push(parseFloat(down) * 28);
      pts2.shift();
      if (simCpuVal) simCpuVal.textContent = `${cpu}%`;
      if (simNetVal) simNetVal.innerHTML = `&darr; ${down} MB/s &bull; &uarr; ${up} KB/s`;
      renderSpark();
    }, 950);
  }

  // 4. Cursor Spotlight on Glass Cards + Scroll Reveal + Count-Up
  document.querySelectorAll('.glass-card').forEach((card) => {
    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      card.style.setProperty('--mx', `${e.clientX - rect.left}px`);
      card.style.setProperty('--my', `${e.clientY - rect.top}px`);
    });
  });

  document.querySelectorAll('.bento-card, .section-head, .os-frame, .download-box').forEach((el) => {
    el.classList.add('reveal');
  });

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('in-view');
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12 }
  );
  document.querySelectorAll('.reveal').forEach((el) => observer.observe(el));

  document.querySelectorAll('.count-up').forEach((el) => {
    const target = Number(el.dataset.target || 0);
    const prefix = el.dataset.prefix || '';
    const suffix = el.dataset.suffix || '';
    let cur = 0;
    const step = Math.max(1, Math.ceil(target / 24));
    const timer = setInterval(() => {
      cur = Math.min(target, cur + step);
      el.textContent = `${prefix}${cur}${suffix}`;
      if (cur >= target) clearInterval(timer);
    }, 32);
  });
})();
