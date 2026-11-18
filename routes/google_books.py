"""Yöneticiye özel Google Books arama ve düzenlenebilir içe aktarma."""
from flask import Blueprint, current_app, render_template, request
from patterns.adapter import GoogleBooksAdapter, GoogleBooksAPI, BookProviderError
from security import role_required
from services.book_service import categories

bp = Blueprint('google_books', __name__, url_prefix='/kitaplar/google')


def provider():
    return GoogleBooksAdapter(GoogleBooksAPI(current_app.config['GOOGLE_BOOKS_API_KEY']))


@bp.route('', methods=['GET','POST'])
@role_required('admin')
def search():
    values = {key:request.form.get(key,'').strip() for key in ('title','author','isbn')}
    results = None
    error = None
    status = 200
    if request.method == 'POST':
        try:
            results = provider().search_books(**values)
        except ValueError as problem:
            error, status = str(problem), 422
        except BookProviderError as problem:
            error = str(problem)
            status = 503 if problem.kind != 'invalid_response' else 502
    return render_template('google_books.html', values=values, results=results, error=error), status


@bp.post('/aktar')
@role_required('admin')
def preview():
    try:
        draft = provider().get_book(request.form.get('source_id',''))
    except BookProviderError as problem:
        status = 422 if problem.kind == 'invalid_id' else 404 if problem.kind == 'not_found' else 502
        return render_template('google_books.html', values={}, results=None, error=str(problem)), status
    return render_template('book_form.html', data=draft.to_form(), book=None,
                           categories=categories(), error=None, import_draft=draft)
