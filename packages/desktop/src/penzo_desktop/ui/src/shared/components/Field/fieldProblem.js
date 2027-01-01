/** Penzo's own wording for an input that fails its constraints. */
export function fieldProblem({ validity, validationMessage, minLength }) {
  // Set by the app itself, so it is already in Penzo's words.
  if (validity.customError) return validationMessage;
  if (validity.valueMissing) return 'Please fill in this field.';
  if (validity.tooShort) return `Use at least ${minLength} characters.`;
  return 'Check this value.';
}
