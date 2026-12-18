# -*- coding: utf-8 -*-
"""Прогон index.html в headless Chromium: консоль, шаги анимации, самопроверка задачи."""
import pathlib
import sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
URL = (ROOT / "index.html").as_uri()
OUT = ROOT / "qa" / "screens"
ART = pathlib.Path("/opt/cursor/artifacts")
OUT.mkdir(parents=True, exist_ok=True)
errors = []

def shot(page, name):
    page.screenshot(path=str(OUT / name), full_page=False)
    if ART.exists():
        page.screenshot(path=str(ART / name), full_page=False)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    page.on("console", lambda m: errors.append("console " + m.type + ": " + m.text) if m.type == "error" else None)
    page.goto(URL)
    page.wait_for_selector("#stage svg")
    body = page.inner_text("body")
    assert "Фофанова Е.Г." in body
    assert "не является официальным вариантом ФИПИ" in body
    assert "MERRY" not in body and "CHRISTMAS" not in body and "HAPPY" not in body
    shot(page, "01-dna.png")
    page.click("#next")
    cap = page.inner_text("#cap")
    assert "Транскрипция" in cap and "А → У" in cap and "урацилом" in cap
    shot(page, "02-transcription.png")
    # первый шаг элонгации модели 1: 1 + 57 + 1 + 1 = 60
    page.fill("#scrub", "60")
    page.dispatch_event("#scrub", "input")
    assert "Элонгация" in page.inner_text("#stageLabel")
    assert "антикодон" in page.inner_text("#cap").lower()
    shot(page, "03-elongation.png")
    page.fill("#scrub", "75")
    page.dispatch_event("#scrub", "input")
    page.click("#decode")
    assert "MERRY CHRISTMAS" in page.inner_text("#chain")
    shot(page, "04-reveal.png")
    page.select_option("#seq", "m2")
    assert "фрагмент" in page.inner_text("#cap").lower() or "ДНК" in page.inner_text("#stageLabel")
    page.select_option("#tablemode", "decoder")
    assert page.input_value("#tablemode") == "fipi"
    page.check("#freestudy")
    page.select_option("#tablemode", "decoder")
    assert "Phe" in page.inner_text("#codebox")
    page.select_option("#tablemode", "fipi")
    shot(page, "05-code-table.png")

    page.set_viewport_size({"width": 1024, "height": 800})
    shot(page, "06-tablet-1024.png")

    page.click("nav.tabs button[data-tab='tasks']")
    page.click("#taskbar button[title='Разминка: короткий фрагмент']")
    assert "ELKA" not in page.inner_text("#taskhost")
    page.fill("#f-mrna", "ГААЦУЦАААГЦЦ")
    page.fill("#f-anticodons", "УУЦ, ГАГ, УУУ, ГГЦ")
    page.fill("#f-peptide", "глу-лей-лиз-ала")
    page.click("#check")
    assert "не засчитан" in page.inner_text("#gradebox")
    assert "ELKA" not in page.inner_text("#festive")
    page.fill("#f-mrna", "5ʹ-ГААЦУЦАААГЦЦ-3ʹ")
    page.click("#check")
    assert "Балл: 3 из 3" in page.inner_text("#gradebox")
    assert "ELKA" in page.inner_text("#festive")
    assert "ёлка" in page.inner_text("#festive")
    shot(page, "07-task-reveal.png")

    page.click("#taskbar button[title='Точечная мутация']")
    page.click("#solve")
    assert "Балл: 3 из 3" in page.inner_text("#gradebox")
    assert "CHRISTMAS" in page.inner_text("#festive")
    shot(page, "08-task-mutation.png")

    page.set_viewport_size({"width": 390, "height": 844})
    page.click("nav.tabs button[data-tab='anim']")
    page.select_option("#seq", "m1")
    shot(page, "09-phone.png")
    browser.close()

print("BROWSER OK")
if errors:
    print("CONSOLE:\n" + "\n".join(errors))
    sys.exit(1)
