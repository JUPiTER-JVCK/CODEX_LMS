/* Harbour Books, basket. Release 41. */
const basket = JSON.parse(localStorage.getItem("basket") || "[]");

export function add(book, price) {
  const line = basket.find((b) => b.book === book);
  if (line) line.count += 1;
  else basket.push({ book, price, count: 1 });
  localStorage.setItem("basket", JSON.stringify(basket));
}

export function total() {
  return basket.reduce((sum, b) => sum + b.price * b.count, 0);
}

export function show(list, sum) {
  list.replaceChildren(...basket.map((b) => {
    const li = document.createElement("li");
    li.textContent = `${b.count} x ${b.book}`;
    return li;
  }));
  sum.textContent = (total() / 100).toFixed(2);
}

document.querySelector("#order")?.addEventListener("submit", () => localStorage.removeItem("basket"));
