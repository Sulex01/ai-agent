export default function Home() {
  return (
    <main style={{ padding: "2rem", fontFamily: "system-ui" }}>
      <h1>FIOS Dashboard</h1>
      <p>
        Use the platform API gateway dashboard at{" "}
        <a href="http://localhost:8000/dashboard">http://localhost:8000/dashboard</a>
      </p>
      <p>Or run <code>npm run dev</code> here and proxy API calls via /api/*</p>
    </main>
  );
}
