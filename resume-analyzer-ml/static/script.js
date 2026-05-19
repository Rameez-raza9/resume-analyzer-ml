/**
 * AI Resume Analyzer — Frontend
 * Uses legacy POST /predict (extended response) and POST /api/v1/report/pdf
 */

(function () {
    "use strict";

    const uploadForm = document.getElementById("uploadForm");
    const resumeInput = document.getElementById("resumeInput");
    const dropZone = document.getElementById("dropZone");
    const fileChip = document.getElementById("fileChip");
    const fileNameEl = document.getElementById("fileName");
    const analyzeBtn = document.getElementById("analyzeBtn");
    const loadingOverlay = document.getElementById("loadingOverlay");
    const resultSection = document.getElementById("resultSection");
    const uploadSection = document.getElementById("uploadSection");
    const categoryValue = document.getElementById("categoryValue");
    const confidenceValue = document.getElementById("confidenceValue");
    const confidenceRing = document.getElementById("confidenceRing");
    const scoresList = document.getElementById("scoresList");
    const previewText = document.getElementById("previewText");
    const errorAlert = document.getElementById("errorAlert");
    const errorMessage = document.getElementById("errorMessage");
    const closeErrorBtn = document.getElementById("closeErrorBtn");
    const tryAgainBtn = document.getElementById("tryAgainBtn");
    const downloadReportBtn = document.getElementById("downloadReportBtn");
    const resumeScoreValue = document.getElementById("resumeScoreValue");
    const resumeGrade = document.getElementById("resumeGrade");
    const skillsCount = document.getElementById("skillsCount");
    const skillsFoundList = document.getElementById("skillsFoundList");
    const missingSkillsList = document.getElementById("missingSkillsList");
    const jobRecommendationsList = document.getElementById("jobRecommendationsList");

    const MAX_FILE_SIZE = 5 * 1024 * 1024;
    const RING_CIRCUMFERENCE = 327;

    let selectedFile = null;
    let lastAnalysis = null;

    if (confidenceRing) {
        confidenceRing.style.strokeDasharray = String(RING_CIRCUMFERENCE);
        confidenceRing.style.strokeDashoffset = String(RING_CIRCUMFERENCE);
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorAlert.hidden = false;
    }

    function hideError() {
        errorAlert.hidden = true;
        errorMessage.textContent = "";
    }

    function showLoading(show) {
        loadingOverlay.hidden = !show;
        analyzeBtn.disabled = show || !selectedFile;
        document.body.style.overflow = show ? "hidden" : "";
    }

    function setFileUI(hasFile, name) {
        dropZone.classList.toggle("has-file", hasFile);
        fileChip.classList.toggle("has-file", hasFile);
        fileNameEl.textContent = name || "No file chosen";
    }

    function updateConfidenceRing(percent) {
        if (!confidenceRing) return;
        const offset = RING_CIRCUMFERENCE - (percent / 100) * RING_CIRCUMFERENCE;
        confidenceRing.style.strokeDashoffset = String(Math.max(0, offset));
    }

    function validateFile(file) {
        if (!file) return "Please select a PDF file.";
        if (!file.name.toLowerCase().endsWith(".pdf")) return "Only PDF files are allowed.";
        if (file.size > MAX_FILE_SIZE) return "File is too large. Maximum size is 5 MB.";
        if (file.size === 0) return "The selected file is empty.";
        return null;
    }

    function setSelectedFile(file) {
        const error = validateFile(file);
        if (error) {
            showError(error);
            selectedFile = null;
            setFileUI(false, "No file chosen");
            analyzeBtn.disabled = true;
            return;
        }
        hideError();
        selectedFile = file;
        setFileUI(true, file.name);
        analyzeBtn.disabled = false;
    }

    function escapeHtml(text) {
        const div = document.createElement("div");
        div.textContent = text;
        return div.innerHTML;
    }

    function renderTags(listEl, items, emptyText) {
        listEl.innerHTML = "";
        listEl.classList.toggle("tag-list-empty", !items || items.length === 0);
        if (!items || items.length === 0) {
            const li = document.createElement("li");
            li.textContent = emptyText;
            listEl.appendChild(li);
            return;
        }
        items.forEach(function (item) {
            const li = document.createElement("li");
            li.textContent = item;
            listEl.appendChild(li);
        });
    }

    function renderJobs(jobs) {
        jobRecommendationsList.innerHTML = "";
        if (!jobs || jobs.length === 0) {
            const li = document.createElement("li");
            li.innerHTML = '<span class="job-title">No recommendations yet</span>';
            jobRecommendationsList.appendChild(li);
            return;
        }
        jobs.forEach(function (job) {
            const li = document.createElement("li");
            li.innerHTML =
                '<div><span class="job-title">' + escapeHtml(job.title) + "</span>" +
                '<br><span class="job-meta">' + escapeHtml(job.category) + "</span></div>" +
                '<span class="job-match">' + job.match_percent + "%</span>";
            jobRecommendationsList.appendChild(li);
        });
    }

    function displayResults(data) {
        lastAnalysis = data;

        categoryValue.textContent = data.category;
        confidenceValue.textContent = data.confidence + "%";
        updateConfidenceRing(data.confidence);
        previewText.textContent = data.preview || "No preview available.";

        if (resumeScoreValue) {
            resumeScoreValue.textContent =
                data.resume_score !== undefined ? data.resume_score + "/100" : "—";
        }
        if (resumeGrade) {
            resumeGrade.textContent = data.resume_grade
                ? "Grade " + data.resume_grade
                : "Grade —";
        }
        if (skillsCount) {
            const skills = data.skills_found || [];
            skillsCount.textContent = String(skills.length);
        }

        renderTags(skillsFoundList, data.skills_found, "No skills detected");
        renderTags(missingSkillsList, data.missing_skills, "Great — no major gaps!");
        renderJobs(data.job_recommendations);

        scoresList.innerHTML = "";
        const scores = data.all_scores || {};
        Object.entries(scores).forEach(function ([category, percent]) {
            const li = document.createElement("li");
            li.innerHTML =
                '<div class="score-row">' +
                "<span>" + escapeHtml(category) + "</span>" +
                "<span>" + percent + "%</span>" +
                "</div>" +
                '<div class="score-bar-bg">' +
                '<div class="score-bar-fill" data-width="' + percent + '"></div>' +
                "</div>";
            scoresList.appendChild(li);
        });

        requestAnimationFrame(function () {
            scoresList.querySelectorAll(".score-bar-fill").forEach(function (bar) {
                bar.style.width = bar.getAttribute("data-width") + "%";
            });
        });

        if (downloadReportBtn) {
            downloadReportBtn.hidden = false;
        }

        resultSection.hidden = false;
        resultSection.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

    async function downloadReport() {
        if (!lastAnalysis) {
            showError("Analyze a resume first before downloading the report.");
            return;
        }
        try {
            downloadReportBtn.disabled = true;
            const response = await fetch("/api/v1/report/pdf?filename=resume.pdf", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(lastAnalysis),
            });
            if (!response.ok) {
                const err = await response.json().catch(function () { return {}; });
                throw new Error(err.error || "Failed to generate PDF report.");
            }
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = "resume_analysis_report.pdf";
            document.body.appendChild(a);
            a.click();
            a.remove();
            URL.revokeObjectURL(url);
        } catch (err) {
            showError(err.message);
        } finally {
            downloadReportBtn.disabled = false;
        }
    }

    ["dragenter", "dragover"].forEach(function (eventName) {
        dropZone.addEventListener(eventName, function (e) {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.add("drag-over");
        });
    });

    ["dragleave", "drop"].forEach(function (eventName) {
        dropZone.addEventListener(eventName, function (e) {
            e.preventDefault();
            e.stopPropagation();
            dropZone.classList.remove("drag-over");
        });
    });

    dropZone.addEventListener("drop", function (e) {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            resumeInput.files = files;
            setSelectedFile(files[0]);
        }
    });

    resumeInput.addEventListener("change", function () {
        if (resumeInput.files.length > 0) {
            setSelectedFile(resumeInput.files[0]);
        }
    });

    closeErrorBtn.addEventListener("click", hideError);

    uploadForm.addEventListener("submit", async function (e) {
        e.preventDefault();
        hideError();

        const validationError = validateFile(selectedFile);
        if (validationError) {
            showError(validationError);
            return;
        }

        const formData = new FormData();
        formData.append("resume", selectedFile);

        showLoading(true);
        resultSection.hidden = true;
        if (downloadReportBtn) downloadReportBtn.hidden = true;

        try {
            const response = await fetch("/predict", {
                method: "POST",
                body: formData,
            });
            const data = await response.json();
            if (!response.ok || !data.success) {
                throw new Error(data.error || "Prediction failed. Please try again.");
            }
            displayResults(data);
        } catch (err) {
            showError(err.message || "Network error. Is the server running?");
        } finally {
            showLoading(false);
        }
    });

    if (downloadReportBtn) {
        downloadReportBtn.addEventListener("click", downloadReport);
    }

    tryAgainBtn.addEventListener("click", function () {
        selectedFile = null;
        lastAnalysis = null;
        resumeInput.value = "";
        setFileUI(false, "No file chosen");
        analyzeBtn.disabled = true;
        resultSection.hidden = true;
        if (downloadReportBtn) downloadReportBtn.hidden = true;
        updateConfidenceRing(0);
        hideError();
        uploadSection.scrollIntoView({ behavior: "smooth" });
    });
})();
