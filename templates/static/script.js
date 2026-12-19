document.addEventListener("DOMContentLoaded", function () {

    // Smooth scrolling for navigation links
    document.querySelectorAll('a[href^="#"]').forEach(function (link) {

        link.addEventListener("click", function (event) {

            const targetId = this.getAttribute("href");
            const target = document.querySelector(targetId);

            if (target) {
                event.preventDefault();

                target.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }

        });

    });


    // Manufacturing year validation
    const yearInput = document.querySelector('input[name="year"]');

    if (yearInput) {

        yearInput.addEventListener("change", function () {

            const year = Number(this.value);
            const currentYear = new Date().getFullYear();

            if (year < 1950 || year > currentYear) {

                alert("Please enter a valid manufacturing year.");

                this.value = "";
            }

        });

    }


    // Predictor form: dependent dropdowns, dataset limits, no page refresh
    const predictorForm = document.getElementById("predictor-form");

    if (predictorForm) {

        const meta = JSON.parse(document.getElementById("tractor-meta").textContent);
        const brandSelect = predictorForm.elements["brand"];
        const modelSelect = predictorForm.elements["model"];
        const yearField = predictorForm.elements["year"];
        const hoursField = predictorForm.elements["hours"];
        const resultBox = document.getElementById("ajax-result");
        const errorBox = document.getElementById("ajax-error");
        const button = predictorForm.querySelector("button[type='submit']");
        const buttonText = button.textContent;

        function showError(message) {
            errorBox.textContent = message;
            errorBox.style.display = message ? "block" : "none";
        }

        // Brand decides which models are available
        brandSelect.addEventListener("change", function () {

            modelSelect.innerHTML = "";

            const first = document.createElement("option");
            first.value = "";
            first.textContent = this.value ? "Select Model" : "Select Brand First";
            modelSelect.appendChild(first);

            (meta.brands[this.value] || []).forEach(function (name) {
                const option = document.createElement("option");
                option.value = name;
                option.textContent = name;
                modelSelect.appendChild(option);
            });

            modelSelect.disabled = !this.value;
            modelSelect.dispatchEvent(new Event("change"));
        });

        // Model decides the year and hours limits
        modelSelect.addEventListener("change", function () {

            const limits = meta.models[this.value];

            yearField.value = "";
            hoursField.value = "";
            yearField.disabled = hoursField.disabled = !limits;

            if (!limits) {
                yearField.placeholder = hoursField.placeholder = "Select Model First";
                document.getElementById("year-hint").textContent = "";
                document.getElementById("hours-hint").textContent = "";
                return;
            }

            yearField.min = limits.year[0];
            yearField.max = limits.year[1];
            hoursField.min = limits.hours[0];
            hoursField.max = limits.hours[1];

            yearField.placeholder = "e.g. " + limits.year[1];
            hoursField.placeholder = "e.g. " + Math.round((limits.hours[0] + limits.hours[1]) / 2);

            document.getElementById("year-hint").textContent =
                "Allowed: " + limits.year[0] + " to " + limits.year[1];
            document.getElementById("hours-hint").textContent =
                "Allowed: " + limits.hours[0].toLocaleString() + " to " +
                limits.hours[1].toLocaleString() + " hours";
        });

        predictorForm.addEventListener("submit", async function (event) {

            event.preventDefault();
            showError("");

            const year = Number(yearField.value);
            const hours = Number(hoursField.value);

            if (year < Number(yearField.min) || year > Number(yearField.max)) {
                return showError("Year must be between " + yearField.min + " and " + yearField.max + ".");
            }

            if (hours < Number(hoursField.min) || hours > Number(hoursField.max)) {
                return showError("Working hours must be between " +
                    Number(hoursField.min).toLocaleString() + " and " +
                    Number(hoursField.max).toLocaleString() + ".");
            }

            button.textContent = "Analyzing Tractor...";
            button.disabled = true;

            try {

                const response = await fetch("/predict_ajax", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(Object.fromEntries(new FormData(predictorForm)))
                });

                const data = await response.json();

                if (data.success) {
                    resultBox.querySelector("img").src = "/tractor_img?brand=" +
                        encodeURIComponent(brandSelect.value) + "&model=" +
                        encodeURIComponent(modelSelect.value);
                    resultBox.querySelector("h2").textContent =
                        "PKR " + Math.round(data.prediction).toLocaleString("en-US");
                    resultBox.querySelector("span").textContent = data.saved
                        ? "AI Generated Price Estimate (saved to history)"
                        : "AI Generated Price Estimate";
                    resultBox.style.display = "block";
                } else {
                    resultBox.style.display = "none";
                    showError(data.message);
                }

            } catch (error) {
                showError("Could not reach the server. Please try again.");
            }

            button.textContent = buttonText;
            button.disabled = false;
        });

    }

    // Budget and comparison forms: no page refresh
    function ajaxForm(formId, url, outputId, errorId, loadingText) {

        const form = document.getElementById(formId);

        if (!form) return;

        const output = document.getElementById(outputId);
        const errorBox = document.getElementById(errorId);
        const button = form.querySelector("button[type='submit']");
        const buttonText = button.textContent;

        form.addEventListener("submit", async function (event) {

            event.preventDefault();
            errorBox.style.display = "none";

            button.textContent = loadingText;
            button.disabled = true;

            try {

                const response = await fetch(url, {
                    method: "POST",
                    body: new FormData(form)
                });

                const data = await response.json();

                if (data.success) {
                    output.innerHTML = data.html;
                } else {
                    output.innerHTML = "";
                    errorBox.textContent = data.message;
                    errorBox.style.display = "block";
                }

            } catch (error) {
                errorBox.textContent = "Could not reach the server. Please try again.";
                errorBox.style.display = "block";
            }

            button.textContent = buttonText;
            button.disabled = false;
        });
    }

    ajaxForm("compare-form", "/compare_ajax", "compare-output", "compare-error", "Comparing...");
    ajaxForm("recommend-form", "/recommend_ajax", "budget-output", "budget-error", "Finding Tractors...");


    // Entrance animation
    const animatedSections = document.querySelectorAll(
        ".hero, .stat-card, .main-card, .chart-card"
    );

    animatedSections.forEach(function (item, index) {

        item.style.animation = "fadeIn 0.7s ease both";
        item.style.animationDelay = (index * 0.05) + "s";

    });


    console.log("TractorIntel website JavaScript loaded successfully.");

});


// AI TRACTOR IMAGE SCANNER
(function () {

    const imageInput = document.getElementById("tractor-image");

    if (!imageInput) return;

    const meta = JSON.parse(document.getElementById("tractor-meta").textContent);
    const preview = document.getElementById("image-preview");
    const scanButton = document.getElementById("scan-button");
    const errorBox = document.getElementById("scan-error");
    const resultBox = document.getElementById("scan-result");
    const scanForm = document.getElementById("scan-form");
    const formError = document.getElementById("scan-form-error");
    const priceBox = document.getElementById("scan-price");
    const yearField = scanForm.elements["year"];
    const hoursField = scanForm.elements["hours"];

    let found = null;   // brand and model recognised from the photo

    // Shrink big phone photos before upload
    function shrinkImage(file) {
        return new Promise(function (resolve, reject) {

            const url = URL.createObjectURL(file);
            const img = new Image();

            img.onload = function () {

                const scale = Math.min(1, 1280 / Math.max(img.width, img.height));
                const canvas = document.createElement("canvas");

                canvas.width = Math.round(img.width * scale);
                canvas.height = Math.round(img.height * scale);
                canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);

                URL.revokeObjectURL(url);
                canvas.toBlob(resolve, "image/jpeg", 0.9);
            };

            img.onerror = function () { reject(new Error("bad image")); };
            img.src = url;
        });
    }

    imageInput.addEventListener("change", function () {

        const file = this.files[0];

        errorBox.style.display = "none";
        resultBox.style.display = "none";

        if (!file) return;

        if (!file.type.startsWith("image/")) {
            errorBox.textContent = "Please select a valid image.";
            errorBox.style.display = "block";
            this.value = "";
            return;
        }

        preview.src = URL.createObjectURL(file);
        preview.style.display = "block";
        scanButton.disabled = false;
    });

    scanButton.addEventListener("click", async function () {

        const file = imageInput.files[0];

        if (!file) return;

        errorBox.style.display = "none";
        resultBox.style.display = "none";
        scanButton.textContent = "Scanning Tractor...";
        scanButton.disabled = true;

        try {

            const blob = await shrinkImage(file);
            const data = new FormData();
            data.append("image", blob, file.name.replace(/\.[^.]+$/, "") + ".jpg");

            const response = await fetch("/scan_image", { method: "POST", body: data });
            const result = await response.json();

            if (!result.success) {
                throw new Error(result.message);
            }

            found = { brand: result.brand, model: result.model };

            // Year and hours limits for the recognised model
            const limits = meta.models[result.model];

            scanForm.reset();
            priceBox.style.display = "none";
            formError.style.display = "none";
            yearField.min = limits.year[0];
            yearField.max = limits.year[1];
            hoursField.min = limits.hours[0];
            hoursField.max = limits.hours[1];
            yearField.placeholder = "e.g. " + limits.year[1];
            hoursField.placeholder = "e.g. " + Math.round((limits.hours[0] + limits.hours[1]) / 2);
            document.getElementById("scan-year-hint").textContent =
                "Allowed: " + limits.year[0] + " to " + limits.year[1];
            document.getElementById("scan-hours-hint").textContent =
                "Allowed: " + limits.hours[0].toLocaleString() + " to " +
                limits.hours[1].toLocaleString() + " hours";

            document.getElementById("scan-match-img").src = result.match_url;
            document.getElementById("scan-details").textContent =
                "Brand: " + result.brand + "  |  Model: " + result.model;
            document.getElementById("scan-notes").textContent = result.close_call
                ? "This model looks very similar to others of the same brand. Please check the model above."
                : "";
            resultBox.style.display = "block";

            // Stay in this section: bring the new fields into view, never jump to the top
            resultBox.scrollIntoView({ behavior: "smooth", block: "start" });

        } catch (error) {
            errorBox.textContent = error.message;
            errorBox.style.display = "block";
        }

        scanButton.textContent = "Scan Tractor";
        scanButton.disabled = false;
    });

    // Price prediction for the scanned tractor (no page refresh)
    scanForm.addEventListener("submit", async function (event) {

        event.preventDefault();
        formError.style.display = "none";

        function fail(message) {
            formError.textContent = message;
            formError.style.display = "block";
            priceBox.style.display = "none";
        }

        const values = Object.fromEntries(new FormData(scanForm));

        if (Object.values(values).some(function (v) { return v === ""; })) {
            return fail("Please fill in every field.");
        }

        const year = Number(values.year);
        const hours = Number(values.hours);

        if (year < Number(yearField.min) || year > Number(yearField.max)) {
            return fail("Year must be between " + yearField.min + " and " + yearField.max + ".");
        }

        if (hours < Number(hoursField.min) || hours > Number(hoursField.max)) {
            return fail("Working hours must be between " +
                Number(hoursField.min).toLocaleString() + " and " +
                Number(hoursField.max).toLocaleString() + ".");
        }

        const button = scanForm.querySelector("button[type='submit']");
        button.textContent = "Analyzing Tractor...";
        button.disabled = true;

        try {

            const response = await fetch("/predict_ajax", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(Object.assign({ brand: found.brand, model: found.model }, values))
            });

            const data = await response.json();

            if (!data.success) {
                fail(data.message);
            } else {
                priceBox.querySelector("h2").textContent =
                    "PKR " + Math.round(data.prediction).toLocaleString("en-US");
                priceBox.querySelector("span").textContent = data.saved
                    ? "AI Generated Price Estimate (saved to history)"
                    : "AI Generated Price Estimate";
                priceBox.style.display = "block";
                priceBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
            }

        } catch (error) {
            fail("Could not reach the server. Please try again.");
        }

        button.textContent = "Predict Price";
        button.disabled = false;
    });

})();
