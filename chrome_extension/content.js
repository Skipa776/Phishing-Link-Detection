// Store results globally
let scanResults = null;
let isScanning = false;

// Function to scan all links
async function scanLinks() {
    // Prevent multiple concurrent scans
    if (isScanning) {
        console.log('Scan already in progress...');
        return { error: 'Scan already in progress' };
    }

    try {
        isScanning = true;
        console.log('Starting scanLinks function...');
        
        // Get all links on the page
        const links = Array.from(document.querySelectorAll('a')).map(a => a.href);
        
        if (links.length === 0) {
            console.log('No links found on page');
            return { links: [] };
        }

        console.log(`Found ${links.length} links to scan`);
        
        // First check if server is available
        try {
            const checkResponse = await fetch('http://localhost:5000/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ links: ['https://www.google.com'] })
            });
            
            if (!checkResponse.ok) {
                throw new Error('Server not responding properly');
            }
        } catch (error) {
            console.error('Server check failed:', error);
            return {
                error: 'Cannot connect to scanning server. Please make sure the backend server is running.',
                links: []
            };
        }
        
        // If server check passed, proceed with actual scan
        const response = await fetch('http://localhost:5000/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ links })
        });

        if (!response.ok) {
            throw new Error(`Server responded with status: ${response.status}`);
        }

        const results = await response.json();
        console.log('Scan results:', results);

        if (!Array.isArray(results)) {
            throw new Error('Invalid response format from server');
        }
        
        // Store results for future use
        scanResults = results;
        
        // Highlight phishing links on the page
        document.querySelectorAll('a').forEach(a => {
            const result = results.find(r => r.url === a.href);
            if (result && result.phishing) {
                // Add a wrapper around the link for better styling
                const wrapper = document.createElement('span');
                wrapper.style.position = 'relative';
                wrapper.style.display = 'inline-block';
                
                // Create warning icon
                const warning = document.createElement('span');
                warning.textContent = '⚠️';
                warning.style.position = 'absolute';
                warning.style.right = '-20px';
                warning.style.top = '50%';
                warning.style.transform = 'translateY(-50%)';
                
                // Style the link
                a.style.border = '2px solid red';
                a.style.backgroundColor = '#fff3cd';
                a.style.padding = '2px 4px';
                a.style.borderRadius = '3px';
                a.title = '⚠️ Warning: This might be a phishing link';
                
                // Replace link with wrapped version
                a.parentNode.insertBefore(wrapper, a);
                wrapper.appendChild(a);
                wrapper.appendChild(warning);
            }
        });
        
        return { links: results };
    } catch (error) {
        console.error('Error in scanLinks:', error);
        return { 
            error: `Failed to scan links: ${error.message}`,
            links: []
        };
    } finally {
        isScanning = false;
    }
}

// Listen for messages
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    console.log('Content script received message:', request);
    
    if (request.type === 'PING') {
        // Respond to ping to confirm content script is running
        sendResponse({status: 'ok'});
        return;
    }
    
    if (request.type === 'GET_RESULTS') {
        // Check if we're already scanning
        if (isScanning) {
            sendResponse({
                error: 'Scan in progress, please wait...',
                links: []
            });
            return;
        }
        
        // Perform a fresh scan
        scanLinks()
            .then(results => {
                console.log('Scan complete, sending results:', results);
                sendResponse(results);
            })
            .catch(error => {
                console.error('Error during scan:', error);
                sendResponse({ 
                    error: error.message,
                    links: []
                });
            });
        
        return true; // Will respond asynchronously
    }
}); 