export default function Plate({ label, value }) {
  return value
    ? <span className="plate"><b>{value}</b><small>{label}</small></span>
    : <span className="plate empty"><b>n/a</b><small>{label}</small></span>
}
