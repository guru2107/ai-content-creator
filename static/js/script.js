/**
 * Switch between different input tabs
 * @param {string} tabName - The name of the tab to show
 * @param {Event} event - The click event
 */
function showTab(tabName, event) {
    const tabs = document.querySelectorAll('.tab-content');
    const buttons = document.querySelectorAll('.tab-button');

    tabs.forEach(tab => tab.classList.remove('active'));
    buttons.forEach(button => button.classList.remove('active'));

    document.getElementById(tabName + '-tab').classList.add('active');
    event.target.classList.add('active');

    // Update form action based on tab
    const form = document.getElementById('content-form');
    form.setAttribute('data-flow', tabName);
    
    // Clear previous output when switching tabs
    document.getElementById('output').innerHTML = '';
}

/**
 * Toggle PPT options visibility based on output type
 */
function togglePptOptions() {
    const pptOptions = document.getElementById('ppt-options');
    const outputType = document.querySelector('input[name="output_type"]:checked').value;
    pptOptions.style.display = outputType === 'ppt' ? 'block' : 'none';
}

// Add event listeners for output type change
document.querySelectorAll('input[name="output_type"]').forEach(radio => {
    radio.addEventListener('change', togglePptOptions);
});

/**
 * Handle form submission with loading states and error handling
 */
document.getElementById('content-form').addEventListener('submit', function(e) {
    e.preventDefault();

    const submitBtn = document.getElementById('submit-btn');
    const outputDiv = document.getElementById('output');
    const originalBtnText = submitBtn.innerHTML;
    
    // Show loading state
    submitBtn.disabled = true;
    submitBtn.innerHTML = 'Generating... <span class="loading"></span>';
    outputDiv.innerHTML = '<div style="text-align: center; padding: 20px;"><div class="loading" style="margin: 0 auto;"></div><p style="margin-top: 15px; color: #667eea;">Creating your content...</p></div>';

    const formData = new FormData(this);
    const outputType = document.querySelector('input[name="output_type"]:checked').value;
    formData.append('output_type', outputType);
    formData.append('flow', this.getAttribute('data-flow') || 'topic');

    console.log('Submitting form...');
    
    fetch('/generate', {
        method: 'POST',
        body: formData
    })
    .then(response => {
        console.log('Response status:', response.status);
        if (!response.ok) {
            return response.json().then(err => {
                throw new Error(err.error || err.details || `HTTP error! status: ${response.status}`);
            });
        }
        return response.json();
    })
    .then(data => {
        console.log('Data received:', data);
        // Reset button state
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalBtnText;
        
        // Display results with animation
        if (data.ppt_url) {
            outputDiv.innerHTML = `
                <h3>✅ Content Generated Successfully!</h3>
                <pre>${escapeHtml(data.content)}</pre>
                <br>
                <a href="${data.ppt_url}" download="generated_content.pptx" class="download-btn">Download PowerPoint</a>
            `;
        } else {
            outputDiv.innerHTML = `
                <h3>✅ Content Generated Successfully!</h3>
                <pre>${escapeHtml(data.content)}</pre>
            `;
        }
        
        // Smooth scroll to output
        outputDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    })
    .catch(error => {
        console.error('Error:', error);
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalBtnText;
        
        outputDiv.innerHTML = `
            <div style="color: #f5576c; padding: 20px; text-align: center;">
                <h3>❌ Error Occurred</h3>
                <p>Failed to generate content. Please check your inputs and try again.</p>
                <p style="font-size: 0.9em; margin-top: 10px;">Error: ${error.message}</p>
            </div>
        `;
    });
});

/**
 * Escape HTML to prevent XSS attacks
 * @param {string} text - The text to escape
 * @returns {string} - Escaped HTML
 */
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Initialize the form with default flow
document.getElementById('content-form').setAttribute('data-flow', 'topic');
