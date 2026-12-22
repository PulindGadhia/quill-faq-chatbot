import { makeFaqSearch, type Dataset } from './faqSearch';

let loading: Promise<ReturnType<typeof makeFaqSearch>> | undefined;
export function staticFaq() {
  loading ??= fetch(import.meta.env.BASE_URL + 'faqs.json').then(async response => {
    if (!response.ok) throw new Error('Could not load the FAQ library.');
    return makeFaqSearch(await response.json() as Dataset);
  }).catch(error => {
    loading = undefined;
    throw error;
  });
  return loading;
}
