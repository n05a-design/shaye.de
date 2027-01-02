def prepare(page, full=False):
    """Trigger native lazy loading, including below the initial viewport."""
    page.evaluate("""async full => {
      const start = scrollY;
      const frame = () => new Promise(resolve => requestAnimationFrame(() => resolve()));
      const decode = async () => {
        await document.fonts.ready;
        await Promise.all([...document.images].filter(el => {
          const r = el.getBoundingClientRect();
          return r.width && r.height && (full || (r.bottom > 0 && r.top < innerHeight));
        }).map(async el => {
          await el.decode();
          if (!el.naturalWidth) throw Error(el.currentSrc);
        }));
        if ([...document.fonts].some(f => f.status === 'error')) throw Error('font load');
      };
      if (full) {
        for(let y=0;y<document.documentElement.scrollHeight;y+=innerHeight*.85) {
          scrollTo({top:y,behavior:'instant'}); await frame();
        }
      }
      await decode();
      scrollTo({top:start,behavior:'instant'}); await frame();
      await document.fonts.ready;
    }""", full)
