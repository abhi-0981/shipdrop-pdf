
// =====================================================
// PARCELDROP PDF TOOL - JAVASCRIPT
// =====================================================


// =====================================================
// OPTION 1 - MULTIPLE PDF UPLOAD
// =====================================================

const pdf = document.getElementById("pdf");

const leftLogo = document.getElementById("left_logo");

const pdfName = document.getElementById("pdf-name");

const logoName = document.getElementById("logo-name");

const button = document.getElementById("replace-btn");

const form = document.getElementById("upload-form");

const pdfList = document.getElementById("pdf-list");

const status = document.getElementById("status");


// PDF SELECT

pdf.addEventListener("change", () => {

    if (pdf.files.length > 0) {

        const count = pdf.files.length;

        if (count === 1) {

            pdfName.textContent = pdf.files[0].name;

        } else {

            pdfName.textContent =
                `${count} PDFs selected`;

        }

        button.disabled = false;

        pdfList.innerHTML = "";

        // File count
        const countText = document.createElement("div");

        countText.className = "file-count";

        countText.textContent =
            `${count} PDF${count > 1 ? "s" : ""} selected`;

        pdfList.appendChild(countText);

        // File names
        Array.from(pdf.files).forEach((file) => {

            const item = document.createElement("div");

            item.className = "file-item";

            const icon = document.createElement("i");

            icon.className = "fa-solid fa-file-pdf";

            const name = document.createElement("span");

            name.textContent = file.name;

            item.appendChild(icon);

            item.appendChild(name);

            pdfList.appendChild(item);

        });

        pdfList.classList.add("show");

    } else {

        resetPDF();

    }

});


// =====================================================
// OPTION 2 - LEFT LOGO UPLOAD
// =====================================================

leftLogo.addEventListener("change", () => {

    if (leftLogo.files.length > 0) {

        logoName.textContent =
            leftLogo.files[0].name;

    } else {

        logoName.textContent =
            "Existing logo will remain";

    }

});


// =====================================================
// OPTION 1 - FORM SUBMIT
// =====================================================

form.addEventListener("submit", (event) => {

    if (!pdf.files.length) {

        event.preventDefault();

        return;

    }

    button.disabled = true;

    button.innerHTML = `
        <i class="fa-solid fa-spinner fa-spin"></i>
        <span>Processing PDF...</span>
    `;

    status.textContent =
        "Please wait while your PDF is being processed...";

    status.classList.add("show");

});


// =====================================================
// RESET PDF
// =====================================================

function resetPDF() {

    pdf.value = "";

    pdfName.textContent =
        "Select one or multiple PDFs";

    pdfList.innerHTML = "";

    pdfList.classList.remove("show");

}


// =====================================================
// RESET LEFT LOGO
// =====================================================

function resetLogo() {

    leftLogo.value = "";

    logoName.textContent =
        "Existing logo will remain";

}


// =====================================================
// OPTION 3 - COURIER PDF CONVERTER
// =====================================================

const courierPdf =
    document.getElementById("courier_pdf");

const courierName =
    document.getElementById("courier-name");

const courierBtn =
    document.getElementById("courier-btn");

const courierForm =
    document.getElementById("courier-form");

const courierStatus =
    document.getElementById("courier-status");


// COURIER PDF SELECT

courierPdf.addEventListener("change", () => {

    if (courierPdf.files.length > 0) {

        const file = courierPdf.files[0];

        courierName.textContent = file.name;

        courierBtn.disabled = false;

    } else {

        courierName.textContent =
            "Select courier label PDF";

        courierBtn.disabled = true;

    }

});


// =====================================================
// COURIER FORM SUBMIT
// =====================================================

courierForm.addEventListener("submit", (event) => {

    if (!courierPdf.files.length) {

        event.preventDefault();

        return;

    }

    courierBtn.disabled = true;

    courierBtn.innerHTML = `
        <i class="fa-solid fa-spinner fa-spin"></i>
        <span>Processing Courier PDF...</span>
    `;

    courierStatus.textContent =
        "Please wait while courier name is being replaced...";

    courierStatus.classList.add("show");

});

