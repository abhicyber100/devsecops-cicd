
import asyncio
import json
import subprocess

from deepeval.models import DeepEvalBaseLLM


class OllamaAdapter(DeepEvalBaseLLM):
    def __init__(self, model="qwen2.5:3b"):
        self.model_name = model
        super().__init__(model=model)

    def load_model(self):
        return self

    def get_model_name(self):
        return self.model_name

    def generate(self, prompt, *args, schema=None, **kwargs):
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "user", "content": str(prompt)}
            ],
            "stream": False,
        }

        if schema is not None:
            payload["format"] = schema.model_json_schema()

        try:
            result = subprocess.run(
                [
                    "sudo", "-n", "docker", "exec", "-i", "minikube",
                    "curl", "--max-time", "120", "-sS",
                    "http://192.168.49.1:11434/api/chat",
                    "-H", "Content-Type: application/json",
                    "-d", "@-",
                ],
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                timeout=130,
                check=False,
            )

        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                "Ollama bridge timed out after 130 seconds"
            ) from exc

        if result.returncode != 0:
            raise RuntimeError(
                f"Ollama bridge failed with exit code "
                f"{result.returncode}. "
                f"STDOUT: {result.stdout.strip()}. "
                f"STDERR: {result.stderr.strip()}"
            )

        try:
            response = json.loads(result.stdout)
            content = response["message"]["content"]
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            raise RuntimeError(
                f"Invalid Ollama response: {result.stdout[:2000]}"
            ) from exc

        if schema is not None:
            try:
                parsed = json.loads(content)
                return schema.model_validate(parsed)
            except Exception as exc:
                raise RuntimeError(
                    f"Ollama returned invalid structured output: "
                    f"{content[:2000]}"
                ) from exc

        return content

    async def a_generate(self, prompt, *args, schema=None, **kwargs):
        return await asyncio.to_thread(
            self.generate,
            prompt,
            *args,
            schema=schema,
            **kwargs,
        )
