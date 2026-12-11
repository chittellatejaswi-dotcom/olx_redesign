import { useLocation } from "react-router-dom";

export interface FlashState {
  flash?: { type: "success" | "error"; text: string };
}

export function Alert({ type, children }: { type: "success" | "error"; children: React.ReactNode }) {
  return (
    <div className={`alert alert-${type}`} role={type === "error" ? "alert" : "status"}>
      {children}
    </div>
  );
}

/** Shows a one-off message passed through `navigate(path, { state: { flash } })`. */
export function Flash() {
  const flash = (useLocation().state as FlashState | null)?.flash;
  return flash ? <Alert type={flash.type}>{flash.text}</Alert> : null;
}
