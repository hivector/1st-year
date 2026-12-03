// Decides how PDFs are shown.
//
// Desktop browsers have a built-in PDF viewer, so the PDF is shown inside
// the page. Phones can't embed PDFs properly (Android shows a blank box with
// an "Open" button, iOS shows only the first page), so on phones the PDF
// opens in a new tab, in the phone's own viewer.

const isPhoneOrTablet =
    /Android|iPhone|iPad|iPod/i.test(navigator.userAgent) ||
    (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

const canEmbedPdf = navigator.pdfViewerEnabled !== false && !isPhoneOrTablet;

// Lets the CSS hide the empty viewer on phones
if (!canEmbedPdf) {
    document.documentElement.classList.add("no-embed");
}

function showPdf(path) {

    if (canEmbedPdf) {
        document.getElementById("pdf-viewer").src = path;
    } else {
        window.open(path, "_blank");
    }

}
