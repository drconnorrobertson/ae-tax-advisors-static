const fs = require('node:fs');
const path = require('node:path');

const pixel = `<!-- Meta Pixel -->
<script>
(function () {
  if (navigator.globalPrivacyControl || window.__aeMetaPixelLoaded) return;
  window.__aeMetaPixelLoaded = true;
  !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
  n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
  n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
  t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}
  (window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
  fbq('set', 'autoConfig', false, '1442036800997548');
  fbq('init', '1442036800997548');
  fbq('trackSingle', '1442036800997548', 'PageView');
})();
</script>
<!-- End Meta Pixel -->`;

module.exports = function installMetaPixel(root) {
  let count = 0;
  for (const entry of fs.readdirSync(root, {recursive: true})) {
    if (path.extname(entry).toLowerCase() !== '.html') continue;
    const file = path.join(root, entry);
    const html = fs.readFileSync(file, 'utf8');
    if (!/<\/head>/i.test(html) || /<meta[^>]+http-equiv=["']refresh["']/i.test(html)) continue;
    if (html.includes('<!-- Meta Pixel -->')) continue;
    if (/\bfbq\s*\(|connect\.facebook\.net\/.*fbevents\.js/i.test(html)) {
      throw new Error('Existing Meta Pixel needs review: ' + entry);
    }
    fs.writeFileSync(file, html.replace(/<\/head>/i, pixel + '\n</head>'));
    count++;
  }
  console.log('Installed Meta Pixel on ' + count + ' public HTML pages.');
};
