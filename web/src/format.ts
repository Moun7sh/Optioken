export function money(dollars: number): string {
  const digits = dollars >= 100 ? 0 : 2;
  return dollars.toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

/** A list price, with as many decimals as it needs: $0.075, $0.10, $4.00. */
export function price(dollars: number): string {
  const cents = dollars.toFixed(2);
  return `$${Number(cents) === dollars ? cents : dollars}`;
}

const short = new Intl.NumberFormat("en-US", {
  notation: "compact",
  maximumFractionDigits: 1,
});

export function compact(value: number): string {
  return short.format(value);
}
