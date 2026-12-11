import { Link } from "react-router-dom";
import type { Category, CategoryCode } from "../api/types";

interface Props {
  categories: Category[];
  selected?: CategoryCode;
}

export function CategoryBar({ categories, selected }: Props) {
  return (
    <nav className="category-bar" aria-label="Categories">
      <div className="container category-list">
        <Link to="/" className={`category-chip${selected ? "" : " active"}`}>
          All categories
        </Link>
        {categories.map((c) => (
          <Link
            key={c.value}
            to={`/?category=${c.value}`}
            className={`category-chip${selected === c.value ? " active" : ""}`}
          >
            {c.label}
          </Link>
        ))}
      </div>
    </nav>
  );
}
