export default function AdulthoodOffer({ due, onConvert }) {
  return due.map((profile) => (
    <section key={profile.id} className="notice" aria-label={`${profile.name} is now an adult`}>
      <p>
        {profile.name} is now 18 or over. You can make this an adult profile. With no free adult
        slot it becomes read-only until one is free or Pro is active. Nothing is removed.
      </p>
      <button type="button" onClick={() => onConvert(profile.id)}>
        Make {profile.name} an adult
      </button>
    </section>
  ));
}
