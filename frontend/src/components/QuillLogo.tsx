export function QuillLogo({ compact = false }: { compact?: boolean }) {
  return <span className="quill-logo">
    <img src={import.meta.env.BASE_URL + 'quill.svg'} width="36" height="36" alt={compact ? 'Quill' : ''} />
    {!compact && 'Quill'}
  </span>;
}
