const { spawn } = require('child_process');
const path = require('path');
const assert = require('assert');

const serverPath = path.resolve(__dirname, '..', 'mcp', 'server.cjs');

console.log('Testing YC Paxel MCP Server at:', serverPath);

const proc = spawn('node', [serverPath], {
  stdio: ['pipe', 'pipe', 'inherit']
});

let outputBuffer = '';
const responses = [];
let finished = false;

function finish(err) {
  if (finished) return;
  finished = true;
  clearTimeout(timer);
  proc.kill();

  if (err) {
    console.error('Test failed with error:', err);
    process.exit(1);
  }

  console.log(`Received ${responses.length} responses from MCP server.`);
  assert(responses.length >= 4, `Expected at least 4 responses, got ${responses.length}`);

  const initRes = responses.find(r => r.id === 1);
  assert(initRes && initRes.result.serverInfo.name === 'yc-paxel-mcp', 'Initialize failed');
  console.log('✓ initialize OK');

  const toolsRes = responses.find(r => r.id === 2);
  assert(toolsRes && toolsRes.result.tools.length >= 4, 'Tools list failed');
  const toolNames = toolsRes.result.tools.map(t => t.name);
  assert(toolNames.includes('paxel_studio'), 'Missing paxel_studio');
  assert(toolNames.includes('paxel_apply_patch'), 'Missing paxel_apply_patch');
  console.log('✓ tools/list OK:', toolNames);

  const resRes = responses.find(r => r.id === 3);
  assert(resRes && resRes.result.resources.length >= 1, 'Resources list failed');
  console.log('✓ resources/list OK:', resRes.result.resources[0].uri);

  const callRes = responses.find(r => r.id === 4);
  assert(callRes && callRes.result && callRes.result.structuredContent, 'Preflight call failed');
  console.log('✓ tools/call (paxel_preflight) OK: Docker running =', callRes.result.structuredContent.dockerRunning);

  console.log('\nALL MCP SERVER TESTS PASSED DETERMINISTICALLY! (100% SUCCESS)');
  process.exit(0);
}

proc.stdout.on('data', (data) => {
  outputBuffer += data.toString();
  const lines = outputBuffer.split('\n');
  outputBuffer = lines.pop();

  for (const line of lines) {
    if (!line.trim()) continue;
    try {
      const parsed = JSON.parse(line.trim());
      responses.push(parsed);
      if (responses.length >= 4) {
        setImmediate(() => finish(null));
      }
    } catch (e) {
      console.error('Failed to parse stdout line:', line);
    }
  }
});

function send(req) {
  proc.stdin.write(JSON.stringify(req) + '\n');
}

// 1. Initialize
send({
  jsonrpc: '2.0',
  id: 1,
  method: 'initialize',
  params: {
    protocolVersion: '2024-11-05',
    capabilities: {},
    clientInfo: { name: 'test-client', version: '1.0.0' }
  }
});

// 2. Tools list
send({
  jsonrpc: '2.0',
  id: 2,
  method: 'tools/list',
  params: {}
});

// 3. Resources list
send({
  jsonrpc: '2.0',
  id: 3,
  method: 'resources/list',
  params: {}
});

// 4. Preflight tool call
send({
  jsonrpc: '2.0',
  id: 4,
  method: 'tools/call',
  params: {
    name: 'paxel_preflight',
    arguments: {}
  }
});

const timer = setTimeout(() => {
  finish(new Error(`Timed out waiting for MCP responses. Received ${responses.length}/4`));
}, 10000);
