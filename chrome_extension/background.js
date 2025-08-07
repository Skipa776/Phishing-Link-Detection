// Listen for installation
chrome.runtime.onInstalled.addListener(() => {
    console.log('Extension installed');
});

// Listen for messages from popup or content script
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    console.log('Background received message:', message);
    
    if (message.type === 'SCAN_PAGE') {
        // Inject content script if not already injected
        chrome.tabs.query({active: true, currentWindow: true}, async function(tabs) {
            const tab = tabs[0];
            try {
                // Try to send a message to check if content script is running
                await chrome.tabs.sendMessage(tab.id, {type: 'PING'});
            } catch (error) {
                // If content script isn't running, inject it
                console.log('Injecting content script...');
                await chrome.scripting.executeScript({
                    target: {tabId: tab.id},
                    files: ['content.js']
                });
            }
            
            // Now send the scan request
            try {
                const response = await chrome.tabs.sendMessage(tab.id, {type: 'GET_RESULTS'});
                sendResponse(response);
            } catch (error) {
                console.error('Error scanning page:', error);
                sendResponse({error: 'Failed to scan page: ' + error.message});
            }
        });
        
        return true; // Will respond asynchronously
    }
}); 