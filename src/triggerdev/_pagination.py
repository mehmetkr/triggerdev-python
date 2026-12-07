"""Typed pagination iterators for list endpoints."""

from __future__ import annotations

from typing import TYPE_CHECKING, Generic, TypeVar

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Awaitable, Callable, Iterator

_T = TypeVar("_T")


class SyncCursorPage(Generic[_T]):
    """A page of results from a cursor-paginated endpoint.

    Iterable over items on this page. Use ``auto_paging_iter`` to
    exhaust all pages, or ``iter_pages`` to iterate page by page.
    """

    data: list[_T]

    def __init__(
        self,
        data: list[_T] | None,
        next_cursor: str | None,
        previous_cursor: str | None,
        fetch_next: Callable[[], SyncCursorPage[_T]] | None,
    ) -> None:
        self.data = data if data is not None else []
        self._next_cursor = next_cursor
        self._previous_cursor = previous_cursor
        self._fetch_next = fetch_next

    @classmethod
    def from_response(
        cls,
        data: list[_T] | None,
        next_cursor: str | None,
        previous_cursor: str | None,
        make_next: Callable[[str], SyncCursorPage[_T]] | None = None,
    ) -> SyncCursorPage[_T]:
        """Construct a page from raw API response fields.

        Args:
            data: Items returned in this page.
            next_cursor: Cursor for the next page, if any.
            previous_cursor: Cursor for the previous page, if any.
            make_next: Factory that fetches the next page given a cursor.

        Returns:
            A populated page instance.
        """
        return cls(
            data=data,
            next_cursor=next_cursor,
            previous_cursor=previous_cursor,
            fetch_next=(lambda: make_next(next_cursor)) if next_cursor and make_next else None,
        )

    def __iter__(self) -> Iterator[_T]:
        return iter(self.data)

    def __len__(self) -> int:
        return len(self.data)

    def has_next_page(self) -> bool:
        """Check whether a next page is available.

        Returns:
            True if a next cursor exists.
        """
        return self._next_cursor is not None

    def get_next_page(self) -> SyncCursorPage[_T] | None:
        """Fetch the next page of results.

        Returns:
            The next page, or None if no more pages.
        """
        if not self.has_next_page() or self._fetch_next is None:
            return None
        return self._fetch_next()

    def iter_pages(self) -> Iterator[SyncCursorPage[_T]]:
        """Iterate over all pages starting from this one.

        Returns:
            An iterator yielding each page in sequence.
        """
        page: SyncCursorPage[_T] | None = self
        while page is not None:
            yield page
            page = page.get_next_page()

    def auto_paging_iter(self) -> Iterator[_T]:
        """Iterate over all items across all pages.

        Returns:
            An iterator yielding each item from every page.
        """
        for page in self.iter_pages():
            yield from page.data


class AsyncCursorPage(Generic[_T]):
    """Async variant of ``SyncCursorPage``."""

    data: list[_T]

    def __init__(
        self,
        data: list[_T] | None,
        next_cursor: str | None,
        previous_cursor: str | None,
        fetch_next: Callable[[], Awaitable[AsyncCursorPage[_T]]] | None,
    ) -> None:
        self.data = data if data is not None else []
        self._next_cursor = next_cursor
        self._previous_cursor = previous_cursor
        self._fetch_next = fetch_next

    @classmethod
    def from_response(
        cls,
        data: list[_T] | None,
        next_cursor: str | None,
        previous_cursor: str | None,
        make_next: Callable[[str], Awaitable[AsyncCursorPage[_T]]] | None = None,
    ) -> AsyncCursorPage[_T]:
        """Construct a page from raw API response fields.

        Args:
            data: Items returned in this page.
            next_cursor: Cursor for the next page, if any.
            previous_cursor: Cursor for the previous page, if any.
            make_next: Async factory that fetches the next page given a cursor.

        Returns:
            A populated page instance.
        """
        return cls(
            data=data,
            next_cursor=next_cursor,
            previous_cursor=previous_cursor,
            fetch_next=(lambda: make_next(next_cursor)) if next_cursor and make_next else None,
        )

    async def __aiter__(self) -> AsyncIterator[_T]:
        for item in self.data:
            yield item

    def __len__(self) -> int:
        return len(self.data)

    def has_next_page(self) -> bool:
        """Check whether a next page is available.

        Returns:
            True if a next cursor exists.
        """
        return self._next_cursor is not None

    async def get_next_page(self) -> AsyncCursorPage[_T] | None:
        """Fetch the next page of results.

        Returns:
            The next page, or None if no more pages.
        """
        if not self.has_next_page() or self._fetch_next is None:
            return None
        return await self._fetch_next()

    async def iter_pages(self) -> AsyncIterator[AsyncCursorPage[_T]]:
        """Iterate over all pages starting from this one.

        Returns:
            An async iterator yielding each page in sequence.
        """
        page: AsyncCursorPage[_T] | None = self
        while page is not None:
            yield page
            page = await page.get_next_page()

    async def auto_paging_iter(self) -> AsyncIterator[_T]:
        """Iterate over all items across all pages.

        Returns:
            An async iterator yielding each item from every page.
        """
        async for page in self.iter_pages():
            for item in page.data:
                yield item


class SyncOffsetPage(Generic[_T]):
    """A page of results from an offset (page-number) paginated endpoint."""

    data: list[_T]

    def __init__(
        self,
        data: list[_T] | None,
        current_page: int | None,
        total_pages: int | None,
        count: int | None,
        fetch_next: Callable[[], SyncOffsetPage[_T]] | None,
    ) -> None:
        self.data = data if data is not None else []
        self._current_page = current_page
        self._total_pages = total_pages
        self._count = count
        self._fetch_next = fetch_next

    @classmethod
    def from_response(
        cls,
        data: list[_T] | None,
        current_page: int | None,
        total_pages: int | None,
        count: int | None,
        make_next: Callable[[int], SyncOffsetPage[_T]] | None = None,
    ) -> SyncOffsetPage[_T]:
        """Construct a page from raw API response fields.

        Args:
            data: Items returned in this page.
            current_page: Current page number (1-based).
            total_pages: Total number of pages.
            count: Total number of items across all pages.
            make_next: Factory that fetches a page by number.

        Returns:
            A populated page instance.
        """
        fetch_next: Callable[[], SyncOffsetPage[_T]] | None = None
        if (
            current_page is not None
            and total_pages is not None
            and current_page < total_pages
            and make_next is not None
        ):
            next_page = current_page + 1

            def _fetch() -> SyncOffsetPage[_T]:
                return make_next(next_page)

            fetch_next = _fetch

        return cls(
            data=data,
            current_page=current_page,
            total_pages=total_pages,
            count=count,
            fetch_next=fetch_next,
        )

    def __iter__(self) -> Iterator[_T]:
        return iter(self.data)

    def __len__(self) -> int:
        return len(self.data)

    def has_next_page(self) -> bool:
        """Check whether a next page is available.

        Returns:
            True if the current page is before the last page.
        """
        if self._current_page is None or self._total_pages is None:
            return False
        return self._current_page < self._total_pages

    def get_next_page(self) -> SyncOffsetPage[_T] | None:
        """Fetch the next page of results.

        Returns:
            The next page, or None if no more pages.
        """
        if not self.has_next_page() or self._fetch_next is None:
            return None
        return self._fetch_next()

    def iter_pages(self) -> Iterator[SyncOffsetPage[_T]]:
        """Iterate over all pages starting from this one.

        Returns:
            An iterator yielding each page in sequence.
        """
        page: SyncOffsetPage[_T] | None = self
        while page is not None:
            yield page
            page = page.get_next_page()

    def auto_paging_iter(self) -> Iterator[_T]:
        """Iterate over all items across all pages.

        Returns:
            An iterator yielding each item from every page.
        """
        for page in self.iter_pages():
            yield from page.data


class AsyncOffsetPage(Generic[_T]):
    """Async variant of ``SyncOffsetPage``."""

    data: list[_T]

    def __init__(
        self,
        data: list[_T] | None,
        current_page: int | None,
        total_pages: int | None,
        count: int | None,
        fetch_next: Callable[[], Awaitable[AsyncOffsetPage[_T]]] | None,
    ) -> None:
        self.data = data if data is not None else []
        self._current_page = current_page
        self._total_pages = total_pages
        self._count = count
        self._fetch_next = fetch_next

    @classmethod
    def from_response(
        cls,
        data: list[_T] | None,
        current_page: int | None,
        total_pages: int | None,
        count: int | None,
        make_next: Callable[[int], Awaitable[AsyncOffsetPage[_T]]] | None = None,
    ) -> AsyncOffsetPage[_T]:
        """Construct a page from raw API response fields.

        Args:
            data: Items returned in this page.
            current_page: Current page number (1-based).
            total_pages: Total number of pages.
            count: Total number of items across all pages.
            make_next: Async factory that fetches a page by number.

        Returns:
            A populated page instance.
        """
        fetch_next: Callable[[], Awaitable[AsyncOffsetPage[_T]]] | None = None
        if (
            current_page is not None
            and total_pages is not None
            and current_page < total_pages
            and make_next is not None
        ):
            next_page = current_page + 1

            def _fetch() -> Awaitable[AsyncOffsetPage[_T]]:
                return make_next(next_page)

            fetch_next = _fetch

        return cls(
            data=data,
            current_page=current_page,
            total_pages=total_pages,
            count=count,
            fetch_next=fetch_next,
        )

    async def __aiter__(self) -> AsyncIterator[_T]:
        for item in self.data:
            yield item

    def __len__(self) -> int:
        return len(self.data)

    def has_next_page(self) -> bool:
        """Check whether a next page is available.

        Returns:
            True if the current page is before the last page.
        """
        if self._current_page is None or self._total_pages is None:
            return False
        return self._current_page < self._total_pages

    async def get_next_page(self) -> AsyncOffsetPage[_T] | None:
        """Fetch the next page of results.

        Returns:
            The next page, or None if no more pages.
        """
        if not self.has_next_page() or self._fetch_next is None:
            return None
        return await self._fetch_next()

    async def iter_pages(self) -> AsyncIterator[AsyncOffsetPage[_T]]:
        """Iterate over all pages starting from this one.

        Returns:
            An async iterator yielding each page in sequence.
        """
        page: AsyncOffsetPage[_T] | None = self
        while page is not None:
            yield page
            page = await page.get_next_page()

    async def auto_paging_iter(self) -> AsyncIterator[_T]:
        """Iterate over all items across all pages.

        Returns:
            An async iterator yielding each item from every page.
        """
        async for page in self.iter_pages():
            for item in page.data:
                yield item
