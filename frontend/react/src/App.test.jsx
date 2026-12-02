
import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import App from "./App";

describe("React App", () => {
  it("renders the application heading", () => {
    render(<App />);

    expect(
      screen.getByText("Git Hooks Demo Project")
    ).toBeInTheDocument();
  });

  it("displays the healthy status", () => {
    render(<App />);

    expect(screen.getByText("UnHealthy")).toBeInTheDocument();
  });
});
