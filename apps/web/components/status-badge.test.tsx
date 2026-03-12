import { render, screen } from "@testing-library/react";

import StatusBadge from "@/components/status-badge";

describe("StatusBadge", () => {
  it("renders the localized label", () => {
    render(<StatusBadge status="approved" />);

    expect(screen.getByText("Aprobado")).toBeInTheDocument();
  });
});
