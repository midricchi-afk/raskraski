document.addEventListener('DOMContentLoaded', () => {
  // Keep the decorative motion visible even if another stylesheet overrides
  // the CSS keyframe transforms.
  const leaf = document.querySelector('.header-banner .header-leaf');
  const secondaryLeaf = document.querySelector('.header-banner .header-leaf-secondary');
  const puzzle = document.querySelector('.header-banner .header-puzzle-piece');
  const snail = document.querySelector('.header-banner .header-snail');
  const snailShadow = document.querySelector('.header-banner .snail-ground-shadow');
  const snailWelcome = document.querySelector('.header-banner .snail-welcome');

  leaf?.animate([
    { transform: 'rotate(18deg) translateY(0)' },
    { transform: 'rotate(22deg) translateY(-6px)' },
    { transform: 'rotate(18deg) translateY(0)' },
    { transform: 'rotate(16deg) translateY(2px)' },
    { transform: 'rotate(20deg) translateY(-4px)' },
    { transform: 'rotate(18deg) translateY(0)' },
  ], { duration: 16000, iterations: Infinity, easing: 'ease-in-out' });

  secondaryLeaf?.animate([
    { transform: 'rotate(-7deg) translateY(0)' },
    { transform: 'rotate(-3deg) translateY(-4px)' },
    { transform: 'rotate(-8deg) translateY(2px)' },
    { transform: 'rotate(-4deg) translateY(-2px)' },
    { transform: 'rotate(-7deg) translateY(0)' },
  ], { duration: 18000, iterations: Infinity, easing: 'ease-in-out' });

  puzzle?.animate([
    { transform: 'translateY(0) rotate(-4deg)' },
    { transform: 'translateY(-8px) rotate(6deg)' },
    { transform: 'translateY(0) rotate(-4deg)' },
  ], { duration: 10000, iterations: Infinity, easing: 'ease-in-out' });

  snail?.animate([
    { transform: 'scale(1)' },
    { transform: 'scale(1.10)' },
    { transform: 'scale(1)' },
  ], { duration: 5200, iterations: Infinity, easing: 'ease-in-out' });

  if (snail && snailShadow) {
    const followSnailShadow = () => {
      const bannerRect = snail.parentElement.getBoundingClientRect();
      const snailRect = snail.getBoundingClientRect();
      const centerX = snailRect.left - bannerRect.left + snailRect.width / 2;
      snailShadow.style.left = `${centerX - snailShadow.offsetWidth / 2}px`;
      window.requestAnimationFrame(followSnailShadow);
    };

    followSnailShadow();
  }

  if (snail && snailWelcome) {
    snail.classList.remove('snail-click-fast');
    snail.style.left = '18%';

    window.setTimeout(() => {
      snailWelcome.classList.add('is-visible');

      const followSnail = () => {
        if (!snailWelcome.classList.contains('is-visible')) return;
        const bannerRect = snail.parentElement.getBoundingClientRect();
        const snailRect = snail.getBoundingClientRect();
        const halfBubble = snailWelcome.offsetWidth / 2;
        const centerX = snailRect.left - bannerRect.left + snailRect.width / 2;
        const isMobile = window.matchMedia('(max-width: 800px)').matches;
        const aheadX = isMobile ? centerX + snailRect.width / 2 + halfBubble + 6 : centerX;
        const safeX = Math.max(halfBubble + 8, Math.min(bannerRect.width - halfBubble - 8, aheadX));
        const snailTop = snailRect.top - bannerRect.top;
        const top = isMobile
          ? Math.max(8, snailTop - snailWelcome.offsetHeight - 8)
          : Math.max(8, snailTop - snailWelcome.offsetHeight - 4);
        snailWelcome.style.left = `${safeX}px`;
        snailWelcome.style.top = `${top}px`;
        window.requestAnimationFrame(followSnail);
      };

      followSnail();
    }, 30000);
  }

  snail?.animate([
    { filter: 'drop-shadow(0 7px 5px rgba(82,59,47,.38)) drop-shadow(0 0 5px rgba(255,211,126,.58)) drop-shadow(0 0 9px rgba(245,157,192,.35))' },
    { filter: 'drop-shadow(0 7px 5px rgba(82,59,47,.38)) drop-shadow(0 0 11px rgba(255,211,126,.95)) drop-shadow(0 0 19px rgba(245,157,192,.78))' },
    { filter: 'drop-shadow(0 7px 5px rgba(82,59,47,.38)) drop-shadow(0 0 5px rgba(255,211,126,.58)) drop-shadow(0 0 9px rgba(245,157,192,.35))' },
  ], { duration: 5200, iterations: Infinity, easing: 'ease-in-out' });

  const banner = document.querySelector('[data-water-banner]');
  const layer = banner?.querySelector('.water-ripple-layer');

  if (!banner || !layer || !window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;

  let lastRipple = 0;

  const addRipple = (event) => {
    const now = performance.now();
    if (now - lastRipple < 180) return;
    lastRipple = now;

    const rect = banner.getBoundingClientRect();
    const ripple = document.createElement('span');
    ripple.className = 'water-ripple';
    ripple.style.left = `${event.clientX - rect.left}px`;
    ripple.style.top = `${event.clientY - rect.top}px`;
    layer.appendChild(ripple);
    ripple.addEventListener('animationend', () => ripple.remove(), { once: true });
  };

  const bannerSnail = banner.querySelector('.header-snail');

  banner.addEventListener('pointerdown', () => {
    if (!bannerSnail) return;
    bannerSnail.classList.remove('snail-click-fast');
    void bannerSnail.offsetWidth;
    bannerSnail.classList.add('snail-click-fast');

    window.setTimeout(() => {
      bannerSnail.classList.remove('snail-click-fast');
    }, 32000);
  });

  banner.addEventListener('pointermove', addRipple);
  banner.addEventListener('pointerdown', addRipple);
});
