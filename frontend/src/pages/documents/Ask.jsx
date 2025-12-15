import { useState } from "react";
import api from "../../api/axios";

export default function Ask() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");

  const askQuestion = async () => {
    const res = await api.post("/api/documents/ask", {
      question,
      top_k: 5,
    });
    setAnswer(res.data.answer);
  };

  return (
    <div>
      <h2>Ask a Question</h2>

      <textarea
        placeholder="Ask something..."
        onChange={(e) => setQuestion(e.target.value)}
      />

      <button onClick={askQuestion}>Ask</button>

      <h3>Answer:</h3>
      <p>{answer}</p>
    </div>
  );
}
