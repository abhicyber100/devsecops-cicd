export default class MockSecurityProvider {
  id() {
    return "devsecops-deterministic-mock";
  }

  async callApi(prompt, context) {
    const response = context?.vars?.mock_response;

    if (typeof response !== "string" || response.length === 0) {
      return { error: "Missing deterministic mock_response test variable" };
    }

    return {
      output: response,
      metadata: {
        mode: "deterministic-mock",
        evaluatedPrompt: prompt
      }
    };
  }
}
