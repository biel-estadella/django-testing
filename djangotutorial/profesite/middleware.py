import time

class ResponseTimeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Codi que s'executa ABANS de la vista
        start_time = time.time()

        response = self.get_response(request)

        # Codi que s'executa DESPRÉS de la vista
        # Només afegirem el header si la resposta és HTML i correcta (200)
        if response.status_code == 200 and 'html' in response['Content-Type']:
            end_time = time.time()
            time_elapsed = end_time - start_time

            # Afegim el temps de càrrega a les capçaleres de la resposta
            response['X-Response-Time'] = f'{time_elapsed:.2f}s'

        return response
