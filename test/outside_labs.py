"""Check that chapter text outside a lab is visible when the page loads.

Checkpoint answers (div.why) stay closed until the reader answers.
Text inside a lab mount may stay closed until that lab's Check.
"""


def hidden_outside_labs(page):
    return page.evaluate('''() => {
      const root = document.querySelector('#page') || document.body;
      const bad = [];
      root.querySelectorAll('*').forEach(function (el) {
        if (el.closest('.wmount')) return;
        if (el.closest('.why')) return;
        if (el.closest('details:not([open])')) return;
        if (el.matches('.cb.compact .bar > span:first-child')) return;
        const style = getComputedStyle(el);
        const closed = el.hidden || style.display === 'none' || style.visibility === 'hidden';
        if (!closed) return;
        if (el.parentElement && el.parentElement !== root) {
          const parent = el.parentElement;
          const parentStyle = getComputedStyle(parent);
          if (parent.hidden || parentStyle.display === 'none' || parentStyle.visibility === 'hidden') return;
        }
        const text = (el.innerText || el.textContent || '').replace(/\\s+/g, ' ').trim();
        if (text) bad.push(el.tagName.toLowerCase() + ': ' + text.slice(0, 90));
      });
      return bad;
    }''')
