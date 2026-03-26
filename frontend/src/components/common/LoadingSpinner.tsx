export default function LoadingSpinner({ message = 'Loading...' }: { message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-12">
      <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-[#0A6FB3]" />
      <p className="mt-3 text-gray-500 text-sm">{message}</p>
    </div>
  );
}
