// VISION AI - Frontend Logic

const languageBtn = document.getElementById("languageBtn");
const imageInput = document.getElementById("imageInput");
const browseBtn = document.getElementById("browseBtn");
const uploadBox = document.getElementById("uploadBox");
const imagePreview = document.getElementById("imagePreview");
const fileName = document.getElementById("fileName");
const analyzeBtn = document.getElementById("analyzeBtn");
const compareBtn = document.getElementById("compareBtn");
const robustnessBtn = document.getElementById("robustnessBtn");
const robustnessResults = document.getElementById("robustnessResults");
const robustnessN = document.getElementById("robustnessN");
const robustnessS = document.getElementById("robustnessS");
const robustnessTable = document.getElementById("robustnessTable");
let robustnessChartInstance = null;
const clearBtn = document.getElementById("clearBtn");
const statusMessage = document.getElementById("statusMessage");
const resultsPanel = document.getElementById("resultsPanel");
const totalObjects = document.getElementById("totalObjects");
const usedModel = document.getElementById("usedModel");
const detectionList = document.getElementById("detectionList");
const classStats = document.getElementById("classStats");
const detectionCanvas = document.getElementById("detectionCanvas");

let currentLanguage = "en";
let selectedImage = null;
// IMAGE COMPRESSION
// Preserves dimensions. Avoids unnecessary quality loss.
// Returns the original file when it is already reasonably sized (keeps PNG transparency).
// Only recompresses oversized images using high JPEG quality.

async function compressImage(file) {

    const MAX_UPLOAD_BYTES = 1.5 * 1024 * 1024;

    if (file.size <= MAX_UPLOAD_BYTES) {
        return file;
    }

    const image = new Image();
    const imageURL = URL.createObjectURL(file);

    try {

        await new Promise((resolve, reject) => {

            image.onload = resolve;
            image.onerror = () => reject(new Error("Could not read the selected image."));
            image.src = imageURL;

        });

        const canvas = document.createElement("canvas");
        canvas.width = image.naturalWidth;
        canvas.height = image.naturalHeight;

        const context = canvas.getContext("2d");
        context.drawImage(image, 0, 0);

        const qualities = [0.92, 0.85, 0.8, 0.72, 0.64, 0.6];
        let selectedBlob = null;

        for (const quality of qualities) {

            const blob = await new Promise(resolve => {
                canvas.toBlob(resolve, "image/jpeg", quality);
            });

            if (!blob) {
                throw new Error("Image compression failed.");
            }

            selectedBlob = blob;

            if (blob.size <= MAX_UPLOAD_BYTES) {
                break;
            }

        }

        const compressedFile = new File(
            [selectedBlob],
            "vision_ai_upload.jpg",
            { type: "image/jpeg" }
        );

        console.log("Original size:", file.size);
        console.log("Compressed size:", compressedFile.size);
        console.log("Image dimensions preserved:", canvas.width, "x", canvas.height);

        return compressedFile;

    } finally {

        URL.revokeObjectURL(imageURL);

    }

}
// DRAW DETECTION BOXES

function drawDetections(image, detections) {

    const canvas = detectionCanvas;
    const context = canvas.getContext("2d");

    canvas.width = image.naturalWidth;
    canvas.height = image.naturalHeight;

    context.drawImage(
        image,
        0,
        0,
        canvas.width,
        canvas.height
    );

    context.lineWidth = Math.max(2, canvas.width / 300);
    context.font = `${Math.max(14, canvas.width / 45)}px Arial`;

    detections.forEach(detection => {

        const [x1, y1, x2, y2] = detection.box;

        const width = x2 - x1;
        const height = y2 - y1;

        const classColors = {
    "person": "#35d0ba",
    "bus": "#647cff",
    "stop sign": "#ff5c7a"
};

const boxColor = classColors[detection.class_name] || "#f5c542";

context.strokeStyle = boxColor;
context.strokeRect(x1, y1, width, height);
        const label =
            `${detection.class_name} ${(detection.confidence * 100).toFixed(1)}%`;

        const textWidth = context.measureText(label).width;
        const labelHeight = Math.max(22, canvas.width / 35);

        context.fillStyle = boxColor;
        context.fillRect(
            x1,
            Math.max(0, y1 - labelHeight),
            textWidth + 12,
            labelHeight
        );

        context.fillStyle = "#080d19";
        context.fillText(
            label,
            x1 + 6,
            Math.max(labelHeight - 5, y1 - 5)
        );

    });

    imagePreview.style.display = "none";
    canvas.style.display = "block";
}


// LANGUAGE SWITCHER

languageBtn.addEventListener("click", () => {

    currentLanguage = currentLanguage === "en" ? "fa" : "en";

    document.documentElement.lang = currentLanguage;
    document.documentElement.dir =
        currentLanguage === "fa" ? "rtl" : "ltr";

    document.body.dir =
        currentLanguage === "fa" ? "rtl" : "ltr";

    document.querySelectorAll("[data-en]").forEach(element => {
        element.textContent =
            element.getAttribute(`data-${currentLanguage}`);
    });

    languageBtn.textContent =
        currentLanguage === "en" ? "فارسی" : "English";
});


// OPEN FILE SELECTOR

browseBtn.addEventListener("click", () => {
    imageInput.click();
});


// HANDLE SELECTED IMAGE

imageInput.addEventListener("change", (event) => {

    const file = event.target.files[0];

    if (file) {
        handleImage(file);
    }

});


// IMAGE VALIDATION AND PREVIEW

function handleImage(file) {

    if (!["image/jpeg", "image/png"].includes(file.type)) {

        statusMessage.textContent =
            currentLanguage === "fa"
                ? "لطفاً یک تصویر JPG یا PNG انتخاب کنید."
                : "Please select a JPG or PNG image.";

        return;
    }

    selectedImage = file;

    fileName.textContent = file.name;

    const imageURL = URL.createObjectURL(file);

    imagePreview.src = imageURL;
    imagePreview.style.display = "block";

    statusMessage.textContent =
        currentLanguage === "fa"
            ? "تصویر با موفقیت انتخاب شد."
            : "Image selected successfully.";

}


// DRAG AND DROP

uploadBox.addEventListener("dragover", (event) => {

    event.preventDefault();
    uploadBox.classList.add("drag-over");

});

uploadBox.addEventListener("dragleave", () => {

    uploadBox.classList.remove("drag-over");

});

uploadBox.addEventListener("drop", (event) => {

    event.preventDefault();

    uploadBox.classList.remove("drag-over");

    const file = event.dataTransfer.files[0];

    if (file) {
        handleImage(file);
    }

});


async function readApiResponse(response) {
    const contentType = response.headers.get("content-type") || "";

    if (contentType.includes("application/json")) {
        const data = await response.json();
        return { data, text: "" };
    }

    const text = await response.text();
    return { data: null, text };
}

function getApiErrorMessage(response, payload, fallbackMessage) {
    const detail = payload?.data?.detail;

    if (typeof detail === "string" && detail.trim()) {
        return detail;
    }

    if (Array.isArray(detail) && detail.length > 0) {
        const messages = detail
            .map(item => (typeof item?.msg === "string" ? item.msg : null))
            .filter(Boolean);

        if (messages.length > 0) {
            return messages.join(", ");
        }
    }

    if (typeof payload?.text === "string" && payload.text.trim()) {
        const compactText = payload.text.replace(/\s+/g, " ").trim().slice(0, 160);
        return `Server error (${response.status}): ${compactText}`;
    }

    return `${fallbackMessage} (${response.status})`;
}

function logUploadFailureDiagnostics({ endpoint, error, response, originalFile, uploadedFile }) {
    console.error("[VISION AI] Request or processing error", {
        endpoint,
        errorName: error?.name || "UnknownError",
        errorMessage: error?.message || String(error),
        httpResponseReceived: response instanceof Response,
        httpStatus: response?.status ?? null,
        originalFileSize: originalFile?.size ?? null,
        originalFileType: originalFile?.type ?? null,
        uploadedFileSize: uploadedFile?.size ?? null,
        uploadedFileType: uploadedFile?.type ?? null
    });
}

// ANALYZE BUTTON

analyzeBtn.addEventListener("click", async () => {

    if (!selectedImage) {
        statusMessage.textContent =
            currentLanguage === "fa"
                ? "ابتدا یک تصویر انتخاب کنید."
                : "Please select an image first.";
        return;
    }

    analyzeBtn.disabled = true;

    statusMessage.textContent =
        currentLanguage === "fa"
            ? "در حال تحلیل تصویر، لطفاً صبر کنید..."
            : "Analyzing image, please wait...";

    resultsPanel.style.display = "none";

    let uploadImage = null;
    let response = null;

    try {

        uploadImage = await compressImage(selectedImage);

        const formData = new FormData();
        formData.append("file", uploadImage);

        const selectedModel = document.querySelector(
            'input[name="model"]:checked'
        ).value;

        formData.append("model_name", selectedModel);

        response = await fetch("/api/detection/analyze", {
            method: "POST",
            body: formData
        });

        const payload = await readApiResponse(response);

        if (!response.ok) {
            throw new Error(
                getApiErrorMessage(response, payload, "Analysis failed")
            );
        }

        const data = payload.data;

        if (!data || !data.result) {
            throw new Error("Invalid analysis response from server.");
        }

        const result = data.result;
// Draw bounding boxes on the image
const image = new Image();

image.onload = () => {
    drawDetections(image, result.detections);
};

image.src = URL.createObjectURL(selectedImage);

        totalObjects.textContent = result.total_objects;
        usedModel.textContent = result.model;

        detectionList.innerHTML = "";
// Calculate class statistics
classStats.innerHTML = "";

const counts = {};

result.detections.forEach(detection => {
    counts[detection.class_name] =
        (counts[detection.class_name] || 0) + 1;
});

// Display class statistics
Object.entries(counts).forEach(([className, count]) => {

    const row = document.createElement("div");
    row.className = "class-stat-item";

    const label = document.createElement("span");
    label.textContent = className;

    const value = document.createElement("strong");
    value.textContent = count;

    row.append(label, value);
    classStats.appendChild(row);
});

        result.detections.forEach((detection, index) => {

            const item = document.createElement("div");
            item.className = "detection-item";

            const name = document.createElement("strong");
            name.textContent =
                `${index + 1}. ${detection.class_name}`;

            const confidence = document.createElement("span");
            confidence.textContent =
                `${(detection.confidence * 100).toFixed(1)}%`;

            item.appendChild(name);
            item.appendChild(confidence);

            detectionList.appendChild(item);

        });
// Restore single-model results
document.querySelector("#resultsPanel > h3").style.display = "";
document.querySelector("#resultsPanel > .results-summary").style.display = "";
document.querySelector("#resultsPanel > #detectionList").style.display = "";
document.querySelector("#resultsPanel > .class-statistics").style.display = "";

// Remove old comparison results
const oldComparison = document.getElementById("comparisonResults");

if (oldComparison) {
    oldComparison.remove();
}
        resultsPanel.style.display = "block";

        statusMessage.textContent =
            currentLanguage === "fa"
                ? "تحلیل تصویر با موفقیت انجام شد."
                : "Image analysis completed successfully.";

    } catch (error) {

        logUploadFailureDiagnostics({
            endpoint: "/api/detection/analyze",
            error,
            response,
            originalFile: selectedImage,
            uploadedFile: uploadImage
        });

        statusMessage.textContent =
            currentLanguage === "fa"
                ? `خطا در تحلیل تصویر: ${error.message}`
                : `Analysis error: ${error.message}`;

    } finally {

        analyzeBtn.disabled = false;

    }

});

// MODEL COMPARISON

compareBtn.addEventListener("click", async () => {

    if (!selectedImage) {
        statusMessage.textContent =
            currentLanguage === "fa"
                ? "ابتدا یک تصویر انتخاب کنید."
                : "Please select an image first.";
        return;
    }

    compareBtn.disabled = true;
    analyzeBtn.disabled = true;

    statusMessage.textContent =
        currentLanguage === "fa"
            ? "در حال مقایسه دو مدل..."
            : "Comparing both models...";

    let uploadImage = null;
    let response = null;

    try {

        uploadImage = await compressImage(selectedImage);

        const formData = new FormData();
        formData.append("file", uploadImage);

        response = await fetch("/api/detection/compare", {
            method: "POST",
            body: formData
        });

        const payload = await readApiResponse(response);

        if (!response.ok) {
            throw new Error(
                getApiErrorMessage(response, payload, "Comparison failed")
            );
        }

        const data = payload.data;

        if (!data || !data.comparison) {
            throw new Error("Invalid comparison response from server.");
        }

        const comparison = data.comparison;

        resultsPanel.style.display = "block";
// Hide previous single-model results
document.querySelector("#resultsPanel > h3").style.display = "none";
document.querySelector("#resultsPanel > .results-summary").style.display = "none";
document.querySelector("#resultsPanel > #detectionList").style.display = "none";
document.querySelector("#resultsPanel > .class-statistics").style.display = "none";

        const modelNames = ["yolov8n", "yolov8s"];

        let comparisonHTML = `
            <h3>
                ${currentLanguage === "fa"
                    ? "نتایج مقایسه مدل‌ها"
                    : "Model Comparison Results"}
            </h3>

            <div class="results-summary">
        `;

        modelNames.forEach(modelName => {

            const result = comparison[modelName];

            const averageConfidence = result.detections.length
                ? (
                    result.detections.reduce(
                        (sum, item) => sum + item.confidence, 0
                    ) / result.detections.length
                  ) * 100
                : 0;

            comparisonHTML += `
                <div class="result-card">
                    <span>${modelName.toUpperCase()}</span>

                    <strong>
                        ${result.total_objects}
                        ${currentLanguage === "fa" ? "شیء" : "Objects"}
                    </strong>

                    <span>
                        ${currentLanguage === "fa"
                            ? "زمان پردازش"
                            : "Inference Time"}
                    </span>

                    <strong>
                        ${result.inference_time_ms} ms
                    </strong>

                    <span>
                        ${currentLanguage === "fa"
                            ? "میانگین اطمینان"
                            : "Average Confidence"}
                    </span>

                    <strong>
                        ${averageConfidence.toFixed(2)}%
                    </strong>
                </div>
            `;
        });

        comparisonHTML += "</div>";
comparisonHTML += `
    <div class="chart-container">
        <h3>
            ${currentLanguage === "fa"
                ? "مقایسه زمان پردازش"
                : "Inference Time Comparison"}
        </h3>
        <canvas id="timeComparisonChart"></canvas>
    </div>

    <div class="chart-container">
        <h3>
            ${currentLanguage === "fa"
                ? "مقایسه میانگین اطمینان"
                : "Average Confidence Comparison"}
        </h3>
        <canvas id="confidenceComparisonChart"></canvas>
    </div>
`;

        let oldComparison = document.getElementById("comparisonResults");

        if (oldComparison) {
            oldComparison.remove();
        }

        const comparisonPanel = document.createElement("div");
        comparisonPanel.id = "comparisonResults";
        comparisonPanel.innerHTML = comparisonHTML;

        resultsPanel.appendChild(comparisonPanel);
const timeValues = modelNames.map(
    name => comparison[name].inference_time_ms
);

const confidenceValues = modelNames.map(name => {
    const detections = comparison[name].detections;

    if (!detections.length) return 0;

    return (
        detections.reduce((sum, item) => sum + item.confidence, 0)
        / detections.length
    ) * 100;
});

const chartLabels = ["YOLOv8n", "YOLOv8s"];

new Chart(document.getElementById("timeComparisonChart"), {
    type: "bar",
    data: {
        labels: chartLabels,
        datasets: [{
            label: currentLanguage === "fa"
                ? "زمان پردازش (میلی‌ثانیه)"
                : "Inference Time (ms)",
            data: timeValues,
            backgroundColor: ["#35d0ba", "#647cff"],
            borderRadius: 8
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: true,
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
});

new Chart(document.getElementById("confidenceComparisonChart"), {
    type: "bar",
    data: {
        labels: chartLabels,
        datasets: [{
            label: currentLanguage === "fa"
                ? "میانگین اطمینان (%)"
                : "Average Confidence (%)",
            data: confidenceValues,
            backgroundColor: ["#35d0ba", "#647cff"],
            borderRadius: 8
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: true,
        scales: {
            y: {
                beginAtZero: true,
                max: 100
            }
        }
    }
});
        statusMessage.textContent =
            currentLanguage === "fa"
                ? "مقایسه مدل‌ها با موفقیت انجام شد."
                : "Model comparison completed successfully.";

    } catch (error) {

        logUploadFailureDiagnostics({
            endpoint: "/api/detection/compare",
            error,
            response,
            originalFile: selectedImage,
            uploadedFile: uploadImage
        });

        statusMessage.textContent =
            currentLanguage === "fa"
                ? `خطا در مقایسه مدل‌ها: ${error.message}`
                : `Comparison error: ${error.message}`;

    } finally {

        compareBtn.disabled = false;
        analyzeBtn.disabled = false;

    }

});


// CLEAR ALL RESULTS
// Hide robustness results
robustnessResults.style.display = "none";

// Clear robustness data
robustnessN.textContent = "-";
robustnessS.textContent = "-";
robustnessTable.innerHTML = "";

// Destroy robustness chart
if (robustnessChartInstance) {
    robustnessChartInstance.destroy();
    robustnessChartInstance = null;
}

// Remove comparison results
const comparisonResults =
    document.getElementById("comparisonResults");

if (comparisonResults) {
    comparisonResults.remove();
}

// Restore normal detection panel elements
document.querySelector("#resultsPanel > h3").style.display = "";
document.querySelector("#resultsPanel > .results-summary").style.display = "";
document.querySelector("#resultsPanel > #detectionList").style.display = "";
document.querySelector("#resultsPanel > .class-statistics").style.display = "";
clearBtn.addEventListener("click", () => {

    // Clear selected image
    selectedImage = null;
    imageInput.value = "";
    fileName.textContent = "";

    // Hide image preview
    imagePreview.src = "";
    imagePreview.style.display = "none";

    // Clear detection canvas
    const context = detectionCanvas.getContext("2d");
    context.clearRect(
        0,
        0,
        detectionCanvas.width,
        detectionCanvas.height
    );

    detectionCanvas.style.display = "none";

    // Reset results
    resultsPanel.style.display = "none";
    totalObjects.textContent = "0";
    usedModel.textContent = "YOLOv8n";
    detectionList.innerHTML = "";
    classStats.innerHTML = "";

    // Reset status
    statusMessage.textContent =
        currentLanguage === "fa"
            ? "تصویر و نتایج پاک شدند."
            : "Image and results cleared.";

});

// ROBUSTNESS ANALYSIS

robustnessBtn.addEventListener("click", async () => {

    if (!selectedImage) {
        statusMessage.textContent =
            currentLanguage === "fa"
                ? "ابتدا یک تصویر انتخاب کنید."
                : "Please select an image first.";
        return;
    }


    robustnessBtn.disabled = true;
    compareBtn.disabled = true;
    analyzeBtn.disabled = true;

    statusMessage.textContent =
        currentLanguage === "fa"
            ? "در حال اجرای آزمایش مقاومت تصویر..."
            : "Running robustness experiments...";

    let uploadImage = null;
    let response = null;

    try {
        uploadImage = await compressImage(selectedImage);

        const formData = new FormData();
        formData.append("file", uploadImage);
        response = await fetch(
            "/api/detection/robustness",
            {
                method: "POST",
                body: formData
            }
        );

        const payload = await readApiResponse(response);

        if (!response.ok) {
            throw new Error(
                getApiErrorMessage(response, payload, "Robustness analysis failed")
            );
        }

        const data = payload.data;

        if (!data || !data.experiments) {
            throw new Error("Invalid robustness response from server.");
        }

        console.log("Robustness Results:", data.experiments);
// Show robustness results panel
robustnessResults.style.display = "block";

// Display total detected objects
robustnessN.textContent =
    data.experiments.original.yolov8n.total_objects;

robustnessS.textContent =
    data.experiments.original.yolov8s.total_objects;
// Build robustness results table
const conditions = [
    { key: "original", label: currentLanguage === "fa" ? "تصویر اصلی" : "Original" },
    { key: "gaussian_noise", label: currentLanguage === "fa" ? "نویز گاوسی" : "Gaussian Noise" },
    { key: "low_brightness", label: currentLanguage === "fa" ? "کاهش روشنایی" : "Low Brightness" },
    { key: "gaussian_blur", label: currentLanguage === "fa" ? "تاری تصویر" : "Gaussian Blur" }
];

let tableHTML = `
<table class="comparison-table">
    <thead>
        <tr>
            <th>${currentLanguage === "fa" ? "شرایط تصویر" : "Image Condition"}</th>
            <th>YOLOv8n</th>
            <th>YOLOv8s</th>
        </tr>
    </thead>
    <tbody>
`;

conditions.forEach(condition => {
    const n = data.experiments[condition.key].yolov8n;
    const s = data.experiments[condition.key].yolov8s;

    tableHTML += `
        <tr>
            <td>${condition.label}</td>
            <td>${n.total_objects}</td>
            <td>${s.total_objects}</td>
        </tr>
    `;
});

tableHTML += `
    </tbody>
</table>
`;

robustnessTable.innerHTML = tableHTML;
// Draw robustness comparison chart

const labels = conditions.map(condition => condition.label);

const yolov8nData = conditions.map(
    condition => data.experiments[condition.key].yolov8n.total_objects
);

const yolov8sData = conditions.map(
    condition => data.experiments[condition.key].yolov8s.total_objects
);

const chartCanvas = document.getElementById("robustnessChart");

if (robustnessChartInstance) {
    robustnessChartInstance.destroy();
}

robustnessChartInstance = new Chart(chartCanvas, {
    type: "bar",
    data: {
        labels: labels,
        datasets: [
            {
                label: "YOLOv8n",
                data: yolov8nData,
                backgroundColor: "#35d0ba"
            },
            {
                label: "YOLOv8s",
                data: yolov8sData,
                backgroundColor: "#647cff"
            }
        ]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
            y: {
                beginAtZero: true,
                ticks: {
                    precision: 0
                },
                title: {
                    display: true,
                    text: currentLanguage === "fa"
                        ? "تعداد اشیای شناسایی‌شده"
                        : "Number of Detected Objects"
                }
            }
        }
    }
});
        statusMessage.textContent =
            currentLanguage === "fa"
                ? "آزمایش مقاومت تصویر با موفقیت انجام شد."
                : "Robustness analysis completed successfully.";

    } catch (error) {

        logUploadFailureDiagnostics({
            endpoint: "/api/detection/robustness",
            error,
            response,
            originalFile: selectedImage,
            uploadedFile: uploadImage
        });

        statusMessage.textContent =
            currentLanguage === "fa"
                ? `خطا در اجرای آزمایش مقاومت تصویر: ${error.message}`
                : `Robustness analysis error: ${error.message}`;

    } finally {

        robustnessBtn.disabled = false;
        compareBtn.disabled = false;
        analyzeBtn.disabled = false;

    }

});

