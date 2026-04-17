"""
DI-контейнер приложения, построенный на dishka (IoC-контейнер).

Области жизни зависимостей:
  - Scope.APP     — создаётся один раз на всё время работы приложения
  - Scope.REQUEST — создаётся заново для каждого HTTP-запроса
"""

from dishka import Provider, Scope, make_async_container, provide
from dishka.integrations.fastapi import FastapiProvider

from .application.use_cases import PlagiarismCheckUseCase


class AppProvider(Provider):
    plagiarism_check_use_case = provide(PlagiarismCheckUseCase, scope=Scope.REQUEST)


def create_container():
    return make_async_container(AppProvider(), FastapiProvider())
