chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message?.type !== 'mcp_tool_call') return;

  (async () => {
    if (message.tool !== 'hello_antigem') {
      throw new Error(`Unknown tool: ${message.tool}`);
    }
    const name = message.args?.name;
    if (typeof name !== 'string' || !name.trim()) {
      throw new Error('name must be a non-empty string');
    }

    const { count = 0 } = await chrome.storage.local.get('count');
    const nextCount = count + 1;
    await chrome.storage.local.set({ count: nextCount });

    return {
      greeting: `Hello ${name.trim()}! AntiGem plugin repo is working.`,
      count: nextCount
    };
  })().then(
    sendResponse,
    (error) =>
      sendResponse({
        isError: true,
        content: [{ type: 'text', text: error?.message || String(error) }]
      })
  );

  return true;
});
