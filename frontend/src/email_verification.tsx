import { useState } from "react";

type Status = "ready" | "loading" | "success" | "error";

const API_VERIFY_URL = "http://127.0.0.1:8000/user/verify";

export default function VerifyEmail() {
  const [token] = useState<string | null>(() =>
    new URLSearchParams(window.location.search).get("token"),
  );

  const [status, setStatus] = useState<Status>(token ? "ready" : "error");
  const [message, setMessage] = useState(
    token
      ? "Click the button to verify your email address."
      : "The verification link does not contain a token.",
  );

  async function verifyEmail() {
    if (!token) return;

    setStatus("loading");
    setMessage("Verifying email address…");

    try {
      const response = await fetch(API_VERIFY_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ token }),
      });

      if (!response.ok) {
        const result = await response.json().catch(() => null);
        throw new Error(
          result?.detail ?? "The link is invalid or has expired.",
        );
      }

      setStatus("success");
      setMessage("Your email address has been verified. You can now sign in.");
    } catch (error) {
      setStatus("error");
      setMessage(
        error instanceof Error ? error.message : "Email verification failed.",
      );
    }
  }

  return (
    <main>
      <h1>Verify your email address</h1>
      <p>{message}</p>

      {status === "ready" && (
        <button type="button" onClick={verifyEmail} disabled={!token}>
          Verify email
        </button>
      )}

      {status === "loading" && <p>Please wait…</p>}
    </main>
  );
}
