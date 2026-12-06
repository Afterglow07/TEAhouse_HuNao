export default function Avatar({ name, src, large = false }) {
  return (
    <span className={large ? "avatar avatar-large" : "avatar"} aria-hidden="true">
      {src ? <img src={src} alt="" referrerPolicy="no-referrer" /> : Array.from(name)[0]}
    </span>
  );
}
