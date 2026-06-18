import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatCard } from "../src/components/StatCard";

describe("StatCard", () => {
  it("renders the label and value", () => {
    render(<StatCard label="Total flights" value={42} />);
    expect(screen.getByText("Total flights")).toBeInTheDocument();
    expect(screen.getByText("42")).toBeInTheDocument();
  });

  it("renders an optional hint when provided", () => {
    render(<StatCard label="Active" value={3} hint="not arrived" />);
    expect(screen.getByText("not arrived")).toBeInTheDocument();
  });
});
