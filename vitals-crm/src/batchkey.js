/** What makes two typed batch numbers the same: letters and digits only, in any case, full-width or not. */
export const batchKey = text => String(text ?? '').normalize('NFKC').toUpperCase().replace(/[^\p{L}\p{N}]/gu, '');
