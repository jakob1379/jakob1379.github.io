import re
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest
from playwright.sync_api import expect


SITE_PATH = Path("site").absolute()
NAV_LABELS = ["Portfolio", "Field notes", "Get in touch"]
# The brand link already leads home, so the homepage nav carries no Portfolio entry.
HOME_NAV_LABELS = NAV_LABELS[1:]


def open_site_page(page, path: str) -> None:
    page.goto(f"file://{SITE_PATH / path}")
    page.wait_for_load_state("networkidle")


def navigation_signature(page) -> dict[str, object]:
    return page.evaluate(
        """
        () => {
          const header = document.querySelector('.site-nav');
          const mark = document.querySelector('.brand-mark');
          const descriptor = document.querySelector('.brand span:last-child');
          const links = document.querySelector('.nav-links');
          const descriptorStyle = getComputedStyle(descriptor);
          const linksStyle = getComputedStyle(links);
          return {
            headerHeight: header.getBoundingClientRect().height,
            markWidth: mark.getBoundingClientRect().width,
            markHeight: mark.getBoundingClientRect().height,
            descriptorFont: descriptorStyle.fontFamily,
            descriptorSize: descriptorStyle.fontSize,
            descriptorSpacing: descriptorStyle.letterSpacing,
            linkGap: linksStyle.gap,
          };
        }
        """
    )


def test_portfolio_is_deployed_at_site_root(page) -> None:
    open_site_page(page, "index.html")

    expect(
        page.get_by_role("heading", name="Tools scientists actually run.")
    ).to_be_visible()
    expect(
        page.get_by_label("Primary navigation").get_by_role("link", name="Field notes")
    ).to_have_attribute("href", "blog/")
    expect(page.get_by_role("link", name="Download CV · PDF")).to_have_attribute(
        "href", "assets/Jakob_Stender_Guldberg_CV.pdf"
    )
    expect(page.locator("link[rel='icon']")).to_have_attribute(
        "href", "assets/goose.png"
    )
    assert (
        page.get_by_label("Primary navigation").get_by_role("link").all_inner_texts()
        == HOME_NAV_LABELS
    )
    expect(page.locator(".md-search")).to_have_count(0)


def test_blog_index_uses_portfolio_design_language(page) -> None:
    open_site_page(page, "blog/index.html")

    expect(page.get_by_role("heading", name="Field notes.")).to_be_visible()
    heading_size = page.get_by_role("heading", name="Field notes.").evaluate(
        "element => parseFloat(getComputedStyle(element).fontSize)"
    )
    assert heading_size <= 88
    expect(page.locator(".brand-mark")).to_have_text("JG")
    expect(page.locator(".note-card")).to_have_count(2)
    assert (
        page.get_by_label("Primary navigation").get_by_role("link").all_inner_texts()
        == NAV_LABELS
    )
    expect(
        page.get_by_label("Primary navigation").get_by_role("link", name="Portfolio")
    ).to_have_attribute("href", "/")
    expect(page.locator(".md-search")).to_have_count(1)
    expect(page.locator("#__config")).not_to_contain_text("navigation.instant")
    expect(page.locator("link[rel='icon']")).to_have_attribute(
        "href", "../assets/goose.png"
    )

    tokens = page.evaluate(
        """
        () => {
          const style = getComputedStyle(document.documentElement);
          return {
            accent: style.getPropertyValue('--field-accent').trim(),
            display: style.getPropertyValue('--field-display').trim(),
          };
        }
        """
    )
    assert tokens["accent"]
    assert "Newsreader" in tokens["display"]


def test_blog_portfolio_links_navigate_and_scroll(page, site_url) -> None:
    destinations = [
        ("Portfolio", "", "#top"),
        ("Get in touch", "#contact", "#contact"),
    ]

    for label, fragment, target in destinations:
        page.goto(f"{site_url}/blog/")
        page.get_by_label("Primary navigation").get_by_role(
            "link", name=label
        ).click()

        expect(page).to_have_url(f"{site_url}/{fragment}")
        expect(page.locator(target)).to_be_in_viewport()


def test_navigation_geometry_matches_between_portfolio_and_blog(page) -> None:
    page.set_viewport_size({"width": 1440, "height": 900})
    open_site_page(page, "index.html")
    portfolio_navigation = navigation_signature(page)

    open_site_page(page, "blog/index.html")
    blog_navigation = navigation_signature(page)

    assert blog_navigation == portfolio_navigation


def test_phone_gutter_matches_between_portfolio_and_blog(page) -> None:
    page.set_viewport_size({"width": 375, "height": 812})
    lefts = []
    for path in ("index.html", "blog/index.html"):
        open_site_page(page, path)
        lefts.append(page.locator(".brand-mark").bounding_box()["x"])

    assert lefts[0] == lefts[1]


def test_blog_mobile_navigation_keeps_search_and_links(page) -> None:
    page.set_viewport_size({"width": 375, "height": 812})
    open_site_page(page, "blog/index.html")

    expect(page.get_by_role("button", name="Menu")).to_have_count(0)
    expect(page.locator(".nav-search")).to_be_visible()
    expect(page.get_by_label("Primary navigation")).to_be_visible()
    mobile_heading_size = page.get_by_role("heading", name="Field notes.").evaluate(
        "element => parseFloat(getComputedStyle(element).fontSize)"
    )
    assert mobile_heading_size <= 65


def test_blog_post_keeps_reading_features(page) -> None:
    open_site_page(page, "blog/posts/using-secrets-in-dotenv/index.html")

    expect(
        page.get_by_role(
            "heading", name="Managing secrets in dotenv files with the keyring"
        )
    ).to_be_visible()
    post_heading_size = page.get_by_role(
        "heading", name="Managing secrets in dotenv files with the keyring"
    ).evaluate("element => parseFloat(getComputedStyle(element).fontSize)")
    assert post_heading_size <= 73
    expect(page.locator(".post-meta")).to_contain_text("Field note 001")
    expect(page.locator("pre code").first).to_contain_text("uv tool install keyring")
    expect(page.locator("script[src*='giscus.app/client.js']")).to_have_count(1)


def test_benchmark_post_renders_its_main_features(page, site_url) -> None:
    page.goto(f"{site_url}/blog/posts/mojo-blood-rust-simd/")

    expect(page.locator(".post-meta")).to_contain_text("Field note 002")

    # Picking a language in one tab group switches the other one too.
    rust_tabs = page.locator(".tabbed-labels").get_by_text("Rust", exact=True)
    expect(rust_tabs).to_have_count(2)
    rust_tabs.first.click()
    expect(page.locator(".filename", has_text="rust/simd.rs")).to_be_visible()
    expect(page.locator(".md-annotation:visible")).to_have_count(3)

    # The numbers sit in the HTML, so they do not depend on scripts.
    expect(page.locator(".bench").first.get_by_role("img")).to_have_count(7)
    expect(page.locator("script[src*='unpkg.com/mermaid@'][integrity]")).to_have_count(1)

    page.get_by_text("How a kernel time is calculated").click()
    expect(page.locator(".arithmatex math")).to_have_count(4)

    page.get_by_text("All the numbers, run 2").click()
    table = page.locator("details[open] .sortable")
    heading = table.get_by_role("button", name="Naive loops, ms")
    heading.click()
    expect(table.locator("tbody tr").first).to_contain_text("5.85")
    heading.click()
    expect(table.locator("tbody tr").first).to_contain_text("274.10")

    archive = page.get_by_role("link", name="Download the source archive")
    assert page.request.get(archive.evaluate("link => link.href")).ok


def test_benchmark_figures_match_the_published_results() -> None:
    subprocess.run(
        [sys.executable, "tools/mojo_blood_rust_figures.py", "--check"], check=True
    )


def test_benchmark_archive_has_no_hidden_files() -> None:
    with tarfile.open("docs/assets/mojo-blood-rust-simd/mojo-blood-rust-bench.tar.gz") as archive:
        parts = [part for name in archive.getnames() for part in Path(name).parts]
    assert not [part for part in parts if part.startswith(".")]


def test_minified_pages_keep_closing_table_tags() -> None:
    """The deploy can minify an already minified site, and minhtml misreads tables
    whose closing tags it dropped the first time."""
    html = (SITE_PATH / "blog/posts/mojo-blood-rust-simd/index.html").read_text()
    for tag in ("table", "tr", "td"):
        assert len(re.findall(rf"<{tag}[ >]", html)) == html.count(f"</{tag}>") > 0


def test_code_copy_button_icon_loads(page, site_url) -> None:
    page.goto(f"{site_url}/blog/posts/using-secrets-in-dotenv/")

    copy_button = page.locator(".md-code__button[data-md-type='copy']").first
    expect(copy_button).to_be_visible()
    copy_button.evaluate(
        """
        async (button) => {
          const mask = getComputedStyle(button, '::after').maskImage;
          const icon = new Image();
          icon.src = JSON.parse(mask.slice('url('.length, -1));
          await icon.decode();
        }
        """
    )


def view_transition_contract(page) -> dict[str, object]:
    return page.evaluate(
        """
        () => {
          const optedIn = [...document.styleSheets].some((sheet) => {
            try {
              return [...sheet.cssRules].some(
                (rule) => rule.constructor.name === 'CSSViewTransitionRule'
              );
            } catch (error) {
              return false;
            }
          });
          const active = document.querySelector('.nav-links a[aria-current]');
          return {
            optedIn,
            active: active ? active.textContent.trim() : null,
            underline: active ? getComputedStyle(active, '::after').viewTransitionName : null,
            items: [...document.querySelectorAll('.nav-links a')].map(
              (link) => getComputedStyle(link).viewTransitionName
            ),
          };
        }
        """
    )


def test_nav_slides_between_portfolio_and_blog(page, site_url) -> None:
    """Both templates must opt in and name the shared links the same, or the
    nav items crossfade instead of sliding to their place on the new page."""
    # Served over HTTP: reading the blog's external stylesheet rules is blocked under file://.
    page.goto(f"{site_url}/")
    if not page.evaluate("() => typeof CSSViewTransitionRule !== 'undefined'"):
        pytest.skip("browser does not support cross-document view transitions")
    portfolio = view_transition_contract(page)

    page.goto(f"{site_url}/blog/")
    blog = view_transition_contract(page)

    for signature in (portfolio, blog):
        assert signature["optedIn"]

    # Names count from the end, so Field notes and Get in touch match across pages.
    assert portfolio["items"] == ["nav-item-2", "nav-item-3"]
    assert blog["items"] == ["nav-item-1", "nav-item-2", "nav-item-3"]

    assert portfolio["active"] is None
    assert blog["active"] == "Field notes"
    assert blog["underline"] == "nav-active"


@pytest.mark.parametrize("color_scheme", ["light", "dark"])
def test_palette_matches_between_portfolio_and_blog(browser, site_url, color_scheme) -> None:
    """The blog renders through Zensical's palette and the portfolio through its
    own stylesheet, so both have to resolve the same colours from the OS."""
    context = browser.new_context(color_scheme=color_scheme)
    try:
        page = context.new_page()
        backgrounds = []
        for path in ("/", "/blog/"):
            page.goto(f"{site_url}{path}")
            page.wait_for_load_state("networkidle")
            backgrounds.append(
                page.evaluate("() => getComputedStyle(document.body).backgroundColor")
            )
    finally:
        context.close()

    assert backgrounds[0] == backgrounds[1]
    assert (backgrounds[0] == "rgb(17, 25, 29)") == (color_scheme == "dark")
