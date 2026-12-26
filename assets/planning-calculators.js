'use strict';

const dollars = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
const percent = new Intl.NumberFormat('en-US', { style: 'percent', minimumFractionDigits: 2 });

const calculators = {
  'cap-rate-calculator'([rent, vacancy, expenses, value]) {
    if (value === 0) return 'Enter a property value greater than zero.';
    if (vacancy > rent) return 'Vacancy and concessions must be no greater than scheduled rent.';
    const income = rent - vacancy - expenses;
    return `Annual net operating income: ${dollars.format(income)}. Cap rate: ${percent.format(income / value)}.`;
  },
  'break-even-calculator'([fixed, price, variable]) {
    if (price <= variable) return 'Sales price must exceed variable cost to calculate a break-even volume.';
    const priceCents = Math.round(price * 100);
    const variableCents = Math.round(variable * 100);
    const contribution = priceCents - variableCents;
    if (contribution <= 0) return 'Sales price must exceed variable cost by at least one cent.';
    const units = Math.ceil(Math.round(fixed * 100) / contribution);
    return `Break-even volume: ${units.toLocaleString('en-US')} units. Sales revenue at break-even volume: ${dollars.format(units * priceCents / 100)}.`;
  },
  'cash-flow-calculator'([opening, receipts, operating, other, reserve]) {
    const closing = opening + receipts - operating - other;
    const shortfall = Math.max(0, reserve - closing);
    return `Estimated month-end cash: ${dollars.format(closing)}. Reserve shortfall: ${dollars.format(shortfall)}.`;
  },
  'client-profitability-calculator'([revenue, hours, laborRate, other]) {
    const contribution = revenue - hours * laborRate - other;
    const margin = revenue > 0 ? percent.format(contribution / revenue) : 'Unavailable with zero revenue';
    return `Client contribution: ${dollars.format(contribution)}. Contribution margin: ${margin}.`;
  },
};

for (const form of document.querySelectorAll('form[data-calculator]')) {
  const calculate = calculators[form.dataset.calculator];
  const display = form.querySelector('output');
  const fields = [...form.querySelectorAll('input[name="metric"]')];
  form.addEventListener('submit', event => {
    event.preventDefault();
    display.textContent = calculate(fields.map(field => field.valueAsNumber));
  });
  form.addEventListener('input', () => { display.textContent = ''; });
}
