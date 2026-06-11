const API_BASE = 'http://127.0.0.1:8000';
export async function analyzePost(post) {
  const response = await fetch(`${API_BASE}/analyze`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(post), mode: 'cors'
  });
  if (!response.ok) throw new Error('Failed');
  return response.json();
}
export async function loadSamplePosts() {
  const response = await fetch(`${API_BASE}/sample`, { mode: 'cors' });
  if (!response.ok) throw new Error('Failed');
  return response.json();
}
export async function getStoredResults() {
  const response = await fetch(`${API_BASE}/results`, { mode: 'cors' });
  if (!response.ok) throw new Error('Failed');
  return response.json();
}
