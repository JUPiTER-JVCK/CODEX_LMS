"""After Check, the lab result stays in the viewport without another scroll."""


def result_on_screen(page, box, result_sel, button_name='Check'):
    button = box.get_by_role('button', name=button_name, exact=True)
    button.scroll_into_view_if_needed()
    button.evaluate(
        'el => { const r = el.getBoundingClientRect();'
        ' if (r.bottom > innerHeight - 160) window.scrollBy(0, r.bottom - (innerHeight - 160)); }'
    )
    before = page.evaluate('() => window.scrollY')
    button.click()
    after = page.evaluate('() => window.scrollY')
    rect = box.locator(result_sel).bounding_box()
    height = page.viewport_size['height']
    visible = bool(rect) and rect['y'] < height and (rect['y'] + rect['height']) > 0
    return after == before and visible
