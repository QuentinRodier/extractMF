#! /usr/bin/python3
# coding: utf-8

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Optional


@dataclass
class Config:
    models: List[str] = field(default_factory=lambda: ['arome'])
    domains: List[str] = field(default_factory=lambda: ['polynesie'])
    date_start: str = '20180501'
    date_end: str = '20180531'
    run_hours: List[int] = field(default_factory=lambda: [0, 6, 12, 18])
    terms: List[str] = field(default_factory=lambda: [f'{i:02d}' for i in range(48)])
    n_workers: Optional[int] = None

    def generate_file_list(self) -> List[List[str]]:
        files = []
        start = datetime.strptime(self.date_start, '%Y%m%d')
        end = datetime.strptime(self.date_end, '%Y%m%d')
        current = start
        while current <= end:
            date_str = current.strftime('%Y%m%d')
            for run_hour in self.run_hours:
                date_hour = f'{date_str}{run_hour:02d}'
                for term in self.terms:
                    for model in self.models:
                        for domain in self.domains:
                            files.append([model, domain, date_hour, term])
            current += timedelta(days=1)
        return files


def user_list_of_files():
    config = Config(
        models=['arome', 'surfex'],
        domains=['polynesie'],
        date_start='20180505',
        date_end='20180505',
        run_hours=[18],
        terms=['00', '01', '02'],
    )
    return config.generate_file_list()
