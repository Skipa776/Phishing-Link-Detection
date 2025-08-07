document.addEventListener('DOMContentLoaded', function() {
    const resultsDiv = document.getElementById('results');
    
    function showError(message) {
        resultsDiv.innerHTML = `
            <div class="error">
                <p>⚠️ ${message}</p>
                <p class="help-text">Make sure the backend server is running at http://localhost:5000</p>
            </div>
        `;
    }
    
    function showResults(response) {
        if (!response) {
            showError('No response received');
            return;
        }

        if (response.error) {
            showError(response.error);
            return;
        }
        
        if (!response.links || !Array.isArray(response.links)) {
            showError('Invalid response from server');
            return;
        }
        
        const phishingLinks = response.links.filter(link => link.phishing);
        const legitimateLinks = response.links.filter(link => !link.phishing);
        
        if (response.links.length === 0) {
            resultsDiv.innerHTML = `
                <div class="info">
                    No links found on this page.
                </div>
            `;
            return;
        }
        
        if (phishingLinks.length > 0) {
            resultsDiv.innerHTML = `
                <div class="alert">
                    ⚠️ Found ${phishingLinks.length} potential phishing link(s):
                    <ul>
                        ${phishingLinks.map(link => `
                            <li class="phishing-link">
                                ${link.url.substring(0, 50)}${link.url.length > 50 ? '...' : ''}
                            </li>
                        `).join('')}
                    </ul>
                </div>
                <div class="stats">
                    Total links scanned: ${response.links.length}
                </div>
            `;
        } else {
            resultsDiv.innerHTML = `
                <div class="safe">
                    ✅ No phishing links detected
                    <p>Scanned ${legitimateLinks.length} links</p>
                </div>
            `;
        }
    }
    
    // Show loading state
    resultsDiv.innerHTML = `
        <div class="loading">
            Scanning page for phishing links...
        </div>
    `;
    
    // Send message to background script
    chrome.runtime.sendMessage({type: 'SCAN_PAGE'}, function(response) {
        if (chrome.runtime.lastError) {
            console.error('Runtime error:', chrome.runtime.lastError);
            showError('Failed to scan page: ' + chrome.runtime.lastError.message);
            return;
        }
        showResults(response);
    });
}); 