import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { App } from "./App";
import { DsaDagGraph } from "./components/DsaDagGraph";

describe("App Foundation, Lazy Routes & Security Shell", () => {
  it("renders CIT SkillBridge header, overview, and toggles dark theme", () => {
    render(<App />);
    expect(screen.getByText("CIT SkillBridge")).toBeInTheDocument();
    expect(
      screen.getByText("Structured engineering mastery, measured by evidence.")
    ).toBeInTheDocument();

    const toggle = screen.getByRole("button", { name: /Switch to dark mode/i });
    fireEvent.click(toggle);
    expect(document.documentElement.classList.contains("dark")).toBe(true);
  });

  it("opens and closes mobile drawer with button and Escape key", () => {
    render(<App />);
    const openBtn = screen.getByRole("button", { name: "Open navigation menu" });
    fireEvent.click(openBtn);
    expect(screen.getByRole("button", { name: "Close navigation menu" })).toHaveAttribute(
      "aria-expanded",
      "true"
    );
    fireEvent.keyDown(window, { key: "Escape" });
    expect(screen.getByRole("button", { name: "Open navigation menu" })).toHaveAttribute(
      "aria-expanded",
      "false"
    );
  });

  it("navigates to login and registration pages with accessible labels", () => {
    window.history.pushState({}, "", "/login");
    render(<App />);
    expect(screen.getByText("Sign in to CIT SkillBridge")).toBeInTheDocument();
    expect(screen.getByLabelText("Email address")).toBeInTheDocument();

    window.history.pushState({}, "", "/register");
    render(<App />);
    expect(screen.getByText("Student Registration")).toBeInTheDocument();
    expect(screen.getByLabelText("Full name")).toBeInTheDocument();
  });

  it("protects admin view when unauthenticated", async () => {
    window.history.pushState({}, "", "/admin");
    render(<App />);
    expect(await screen.findByText("Administrator Access Required")).toBeInTheDocument();
  });
});

describe("DsaDagGraph Interactive Controls", () => {
  it("supports zoom, reset, and node selection highlighting prerequisites", () => {
    render(
      <MemoryRouter>
        <DsaDagGraph
          roadmap={{
            nodes: [
              {
                id: "n1",
                slug: "arrays",
                title: "Arrays",
                stage_number: 1,
                availability_status: "AVAILABLE",
                is_unlocked: true,
                mastery_state: "MASTERED",
              },
              {
                id: "n2",
                slug: "two-pointers",
                title: "Two Pointers",
                stage_number: 2,
                availability_status: "AVAILABLE",
                is_unlocked: true,
                mastery_state: "LEARNING",
              },
            ],
            edges: [{ source_id: "n1", target_id: "n2" }],
          }}
        />
      </MemoryRouter>
    );

    fireEvent.click(screen.getByRole("button", { name: "Zoom in graph" }));
    expect(screen.getByText(/Zoom 105%/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Reset graph position" }));
    expect(screen.getByText(/Zoom 90%/)).toBeInTheDocument();

    fireEvent.click(screen.getAllByRole("button", { name: /Two Pointers/i })[0]);
    expect(screen.getByText("Prerequisites (1)")).toBeInTheDocument();
  });
});
