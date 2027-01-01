"""After Check, the lab result is fully on screen. The page may scroll just enough to show it."""


def result_on_screen(page, box, result_sel, button_name='Check', *, miss_smooth=False):
    button = box.get_by_role('button', name=button_name, exact=True)
    button.scroll_into_view_if_needed()
    button.evaluate(
        'el => { const r = el.getBoundingClientRect();'
        ' window.scrollBy(0, r.bottom - (innerHeight - 8)); }'
    )
    if miss_smooth:
        box.locator(result_sel).evaluate('''el => {
            el.scrollIntoView = function (options) {
                delete el.scrollIntoView;
                if (options.behavior !== 'smooth') el.scrollIntoView(options);
            };
        }''')
    button.click()
    height = page.viewport_size['height']
    width = page.viewport_size['width']
    for _ in range(40):
        rect = box.locator(result_sel).bounding_box()
        if rect and rect['y'] >= 0 and rect['y'] + rect['height'] <= height + 1 and rect['x'] >= 0 and rect['x'] + rect['width'] <= width + 1:
            return True
        page.wait_for_timeout(50)
    return False
