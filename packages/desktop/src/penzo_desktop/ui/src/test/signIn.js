import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

export async function signIn() {
  await userEvent.type(await screen.findByLabelText('Password'), 'password123456');
  await userEvent.click(screen.getByRole('button', { name: 'Unlock' }));
  await screen.findByRole('heading', { name: 'Who is using Penzo?' });
}
