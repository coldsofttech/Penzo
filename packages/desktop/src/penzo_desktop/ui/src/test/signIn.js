import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

export async function chooseProfile() {
  await userEvent.click(await screen.findByRole('button', { name: /Asha/ }));
}

export async function signIn() {
  await chooseProfile();
  await userEvent.type(screen.getByLabelText('Password'), 'password123456');
  await userEvent.click(screen.getByRole('button', { name: 'Log in' }));
  await screen.findByRole('heading', { name: /^(Hello|Good|Happy|Merry)\b.*, Asha/ });
}
