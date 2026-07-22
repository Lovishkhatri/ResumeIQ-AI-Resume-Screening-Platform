document.addEventListener('DOMContentLoaded', () => {
  const forms = document.querySelectorAll('form');
  forms.forEach((form) => {
    form.addEventListener('submit', () => document.body.classList.add('is-loading'));
  });

  const toggle = document.querySelector('.theme-toggle');
  const root = document.documentElement;

  const setTheme = (theme) => {
    root.setAttribute('data-theme', theme);
    if (toggle) {
      toggle.setAttribute('aria-pressed', String(theme === 'dark'));
      const label = toggle.querySelector('.theme-toggle__label');
      const icon = toggle.querySelector('.theme-toggle__icon');
      if (label) {
        label.textContent = theme === 'dark' ? 'Dark' : 'Light';
      }
      if (icon) {
        icon.textContent = theme === 'dark' ? '☾' : '☀';
      }
    }
    localStorage.setItem('resumeiq-theme', theme);
  };

  const storedTheme = localStorage.getItem('resumeiq-theme') || 'light';
  setTheme(storedTheme);

  if (toggle) {
    toggle.addEventListener('click', () => {
      const nextTheme = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      setTheme(nextTheme);
    });
  }

  const uploadSurface = document.querySelector('.upload-surface');
  const fileInput = document.querySelector('input[type="file"]');
  const uploadText = document.querySelector('[data-upload-label]');

  const setUploadLabel = (label) => {
    if (uploadText) {
      uploadText.textContent = label;
    }
  };

  if (uploadSurface && fileInput) {
    const openFilePicker = () => fileInput.click();

    uploadSurface.addEventListener('click', openFilePicker);
    uploadSurface.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        openFilePicker();
      }
    });

    ['dragenter', 'dragover'].forEach((eventName) => {
      uploadSurface.addEventListener(eventName, (event) => {
        event.preventDefault();
        uploadSurface.classList.add('dragover');
      });
    });

    ['dragleave', 'dragend', 'drop'].forEach((eventName) => {
      uploadSurface.addEventListener(eventName, (event) => {
        event.preventDefault();
        uploadSurface.classList.remove('dragover');
      });
    });

    uploadSurface.addEventListener('drop', (event) => {
      const droppedFiles = event.dataTransfer?.files;
      if (droppedFiles && droppedFiles.length) {
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(droppedFiles[0]);
        fileInput.files = dataTransfer.files;
        setUploadLabel(droppedFiles[0].name);
      }
    });

    fileInput.addEventListener('change', () => {
      const selectedFile = fileInput.files?.[0];
      if (selectedFile) {
        setUploadLabel(selectedFile.name);
      } else {
        setUploadLabel('Drag & drop your resume here');
      }
    });
  }

  const scoreRing = document.querySelector('[data-score-ring]');
  if (scoreRing) {
    const scoreValue = scoreRing.dataset.score;
    if (scoreValue) {
      scoreRing.style.setProperty('--score', scoreValue);
      const innerValue = scoreRing.querySelector('.score-ring__inner span');
      if (innerValue) {
        innerValue.textContent = `${scoreValue}%`;
      }
    }
  }
});
