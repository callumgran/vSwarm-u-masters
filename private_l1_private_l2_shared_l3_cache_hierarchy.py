from typing import Optional

from m5.objects import (
    BadAddr,
    BaseCPU,
    BaseXBar,
    Cache,
    L2XBar,
    SystemXBar,
    FetchDirectedPrefetcher,
    PIFPrefetcher,
    BOPPrefetcher,
    TaggedPrefetcher,
    SmsPrefetcher,
    MultiPrefetcher,
    StridePrefetcher,
    SlimAMPMPrefetcher,
    IndirectMemoryPrefetcher,
    SignaturePathPrefetcherV2,
    DCPTPrefetcher
)
from m5.params import Port

from gem5.isas import ISA
from gem5.utils.override import overrides

from gem5.components.boards.abstract_board import AbstractBoard

from gem5.components.cachehierarchies.abstract_cache_hierarchy import (
    AbstractCacheHierarchy,
)
from gem5.components.cachehierarchies.abstract_three_level_cache_hierarchy import (
    AbstractThreeLevelCacheHierarchy,
)
from gem5.components.cachehierarchies.classic.abstract_classic_cache_hierarchy import (
    AbstractClassicCacheHierarchy,
)
from gem5.components.cachehierarchies.classic.caches.l1dcache import L1DCache
from gem5.components.cachehierarchies.classic.caches.l1icache import L1ICache
from gem5.components.cachehierarchies.classic.caches.l2cache import L2Cache
from gem5.components.cachehierarchies.classic.caches.mmu_cache import MMUCache
from m5.objects.ReplacementPolicies import *

# Cache hierarchy based on Arm Neoverse V2
class PrivateL1PrivateL2SharedL3CacheHierarchy(
    AbstractClassicCacheHierarchy, AbstractThreeLevelCacheHierarchy
):
    def _get_default_membus(self) -> SystemXBar:
        membus = SystemXBar(width=64)
        membus.badaddr_responder = BadAddr()
        membus.default = membus.badaddr_responder.pio
        return membus

    def __init__(
        self,
        l1i_size: str = "64KiB",
        l1i_assoc: int = 4,
        l1i_tag_latency: int = 1,
        l1i_data_latency: int = 1,
        l1i_response_latency: int = 2,
        l1i_mshrs: int = 8,
        l1i_tgts_per_mshr: int = 8,
        l1i_prefetcher=None,

        l1d_size: str = "64KiB",
        l1d_assoc: int = 4,
        l1d_tag_latency: int = 1,
        l1d_data_latency: int = 1,
        l1d_response_latency: int = 2,
        l1d_mshrs: int = 16,
        l1d_tgts_per_mshr: int = 16,
        l1d_write_buffers: int = 24,
        l1d_prefetcher=None,

        l2_size: str = "1MiB",
        l2_assoc: int = 8,
        l2_tag_latency = 2,
        l2_data_latency = 4,
        l2_response_latency = 5,
        l2_mshrs: int = 32,
        l2_tgts_per_mshr: int = 16,
        l2_write_buffers: int = 24,
        l2_clusivity: str = "mostly_incl",
        l2_prefetcher=None,

        l3_size: str = "16MiB",
        l3_assoc: int = 16,
        l3_tag_latency: int = 20,
        l3_data_latency: int = 20,
        l3_response_latency: int = 12,
        l3_mshrs: int = 64,
        l3_tgts_per_mshr: int = 16,
        l3_clusivity: str = "mostly_incl",
        l3_prefetcher=None,

        membus: Optional[BaseXBar] = None,

        enable_fdp_prefetcher: bool = False,

        fdp_pfq_size: int = 64,
        fdp_tq_size: int = 64,
        fdp_squash_prefetches: bool = True,
        fdp_cache_snoop: bool = True,
    ) -> None:
        AbstractClassicCacheHierarchy.__init__(self=self)
        AbstractThreeLevelCacheHierarchy.__init__(
            self,
            l1i_size=l1i_size,
            l1i_assoc=l1i_assoc,
            l1d_size=l1d_size,
            l1d_assoc=l1d_assoc,
            l2_size=l2_size,
            l2_assoc=l2_assoc,
            l3_size=l3_size,
            l3_assoc=l3_assoc,
        )

        self._l1i_tag_latency = l1i_tag_latency
        self._l1i_data_latency = l1i_data_latency
        self._l1i_response_latency = l1i_response_latency
        self._l1i_mshrs = l1i_mshrs
        self._l1i_tgts_per_mshr = l1i_tgts_per_mshr
        self._l1i_prefetcher = l1i_prefetcher

        # L1D
        self._l1d_tag_latency = l1d_tag_latency
        self._l1d_data_latency = l1d_data_latency
        self._l1d_response_latency = l1d_response_latency
        self._l1d_mshrs = l1d_mshrs
        self._l1d_tgts_per_mshr = l1d_tgts_per_mshr
        self._l1d_write_buffers = l1d_write_buffers
        self._l1d_prefetcher = l1d_prefetcher

        self._l2_tag_latency = l2_tag_latency
        self._l2_data_latency = l2_data_latency
        self._l2_response_latency = l2_response_latency
        self._l2_mshrs = l2_mshrs
        self._l2_tgts_per_mshr = l2_tgts_per_mshr
        self._l2_write_buffers = l2_write_buffers
        self._l2_clusivity = l2_clusivity
        self._l2_prefetcher = l2_prefetcher

        self._l3_tag_latency = l3_tag_latency
        self._l3_data_latency = l3_data_latency
        self._l3_response_latency = l3_response_latency
        self._l3_mshrs = l3_mshrs
        self._l3_tgts_per_mshr = l3_tgts_per_mshr
        self._l3_clusivity = l3_clusivity
        self._l3_prefetcher = l3_prefetcher

        self._enable_fdp_prefetcher = enable_fdp_prefetcher

        self._fdp_pfq_size = fdp_pfq_size
        self._fdp_tq_size = fdp_tq_size
        self._fdp_squash_prefetches = fdp_squash_prefetches
        self._fdp_cache_snoop = fdp_cache_snoop

        self.membus = membus if membus else self._get_default_membus()


    def _create_fdp_prefetcher(self) -> FetchDirectedPrefetcher:
        fdp = FetchDirectedPrefetcher()
        fdp.pfq_size = self._fdp_pfq_size
        fdp.tq_size = self._fdp_tq_size
        fdp.squash_prefetches = self._fdp_squash_prefetches
        fdp.cache_snoop = self._fdp_cache_snoop
        fdp.prefetch_on_access = True
        fdp.use_virtual_addresses = True

        return fdp

    def _create_pif_prefetcher(self, core_id: int) -> PIFPrefetcher:
        pif = PIFPrefetcher()
        pif.prec_spatial_region_bits = self._pif_prec_spatial_region_bits
        pif.succ_spatial_region_bits = self._pif_succ_spatial_region_bits
        pif.stream_address_buffer_entries = self._pif_stream_address_buffer_entries
        pif.history_buffer_size = self._pif_history_buffer_size
        return pif

    # ---------- Cache builders ----------

    def _create_l1i_cache(self, core_id: int) -> Cache:
        cache = L1ICache(size=self._l1i_size)
        cache.assoc = self._l1i_assoc
        cache.tag_latency = self._l1i_tag_latency
        cache.data_latency = self._l1i_data_latency
        cache.response_latency = self._l1i_response_latency
        cache.mshrs = self._l1i_mshrs
        cache.tgts_per_mshr = self._l1i_tgts_per_mshr

        # L1I prefetcher: FDP > PIF > user-provided
        if self._enable_fdp_prefetcher:
            cache.prefetcher = self._create_fdp_prefetcher()
        elif self._l1i_prefetcher:
            prefetcher_class = type(self._l1i_prefetcher)
            cache.prefetcher = prefetcher_class()

        return cache

    def _create_l1d_cache(self, core_id: int) -> Cache:
        cache = L1DCache(size=self._l1d_size)
        cache.assoc = self._l1d_assoc
        cache.tag_latency = self._l1d_tag_latency
        cache.data_latency = self._l1d_data_latency
        cache.response_latency = self._l1d_response_latency
        cache.mshrs = self._l1d_mshrs
        cache.tgts_per_mshr = self._l1d_tgts_per_mshr
        cache.write_buffers = self._l1d_write_buffers
        cache.replacement_policy = RRIPRP()

        if self._l1d_prefetcher:
            prefetcher_class = type(self._l1d_prefetcher)
            cache.prefetcher = prefetcher_class()
        else:
            mp = MultiPrefetcher()
            stride = StridePrefetcher()
            pagey = SlimAMPMPrefetcher()
            sms_l1 = SmsPrefetcher()
            stride.degree = 2
            pagey.ampm.start_degree = 2
            sms_l1.region_size = 4096
            sms_l1.queue_size = 16
            sms_l1.latency = 1
            sms_l1.use_virtual_addresses = True
            mp.prefetchers = [stride, pagey, sms_l1]
            cache.prefetcher = mp

        return cache

    def _create_l2_cache(self, core_id: int) -> Cache:
        cache = L2Cache(size=self._l2_size)
        cache.assoc = self._l2_assoc
        cache.tag_latency = self._l2_tag_latency
        cache.data_latency = self._l2_data_latency
        cache.response_latency = self._l2_response_latency
        cache.mshrs = self._l2_mshrs
        cache.tgts_per_mshr = self._l2_tgts_per_mshr
        cache.write_buffers = self._l2_write_buffers
        cache.clusivity = self._l2_clusivity
        cache.replacement_policy = RRIPRP()

        if self._l2_prefetcher:
            prefetcher_class = type(self._l2_prefetcher)
            cache.prefetcher = prefetcher_class()
        else:
            mp = MultiPrefetcher()

            def _make_sip() -> IndirectMemoryPrefetcher:
                sip = IndirectMemoryPrefetcher()
                sip.use_virtual_addresses = True
                return sip


            cmc = SignaturePathPrefetcherV2()

            gsms = SmsPrefetcher()
            gsms.region_size = 4096
            gsms.pht_size = 16384
            gsms.ft_size  = 64
            gsms.queue_size = 64
            gsms.latency = 1
            gsms.use_virtual_addresses = False

            bo = BOPPrefetcher()
            bo.degree = 2

            mp.prefetchers = [_make_sip(), cmc, bo, gsms]
            cache.prefetcher = mp

        return cache

    def _create_l3_cache(self) -> Cache:
        cache = Cache()
        cache.size = self._l3_size
        cache.assoc = self._l3_assoc
        cache.tag_latency = self._l3_tag_latency
        cache.data_latency = self._l3_data_latency
        cache.response_latency = self._l3_response_latency
        cache.mshrs = self._l3_mshrs
        cache.tgts_per_mshr = self._l3_tgts_per_mshr
        cache.clusivity = self._l3_clusivity
        return cache

    @overrides(AbstractClassicCacheHierarchy)
    def get_mem_side_port(self) -> Port:
        return self.membus.mem_side_ports

    @overrides(AbstractClassicCacheHierarchy)
    def get_cpu_side_port(self) -> Port:
        return self.membus.cpu_side_ports

    @overrides(AbstractCacheHierarchy)
    def incorporate_cache(self, board: AbstractBoard) -> None:
        board.connect_system_port(self.membus.cpu_side_ports)

        for _, port in board.get_mem_ports():
            self.membus.mem_side_ports = port

        # L3 + L2 bus
        self.l3_cache = self._create_l3_cache()

        self.l2_to_l3_bus = L2XBar()
        self.l3_cache.mem_side = self.membus.cpu_side_ports
        self.l3_cache.cpu_side = self.l2_to_l3_bus.mem_side_ports

        self.l2buses = [L2XBar() for _ in range(board.get_processor().get_num_cores())]

        fdp_prefetchers = []
        pif_prefetchers = []

        self.mmucache = MMUCache(size="32KiB")
        self.mmucache.tag_latency = 8
        self.mmucache.data_latency = 8
        self.mmucache.response_latency = 8
        self.mmucache.mshrs = 32
        self.mmucache.tgts_per_mshr = 16
        # PageWalker prefetcher described by arm
        self.mmucache.prefetcher = TaggedPrefetcher()
        self.mmucache.prefetcher.degree = 1
        self.mmucache.prefetcher.use_virtual_addresses = False
        
        self.mmucache.mem_side = self.membus.cpu_side_ports
        self.mmubus = L2XBar(width=64)
        self.mmubus.mem_side_ports = self.mmucache.cpu_side

        for i, cpu in enumerate(board.get_processor().get_cores()):
            l2_cache = self._create_l2_cache(i)
            l2_node = self.add_root_child(f"l2-cache-{i}", l2_cache)

            l1i_cache = self._create_l1i_cache(i)
            l1d_cache = self._create_l1d_cache(i)
            
            l1i_node = l2_node.add_child(f"l1i-cache-{i}", l1i_cache)
            l1d_node = l2_node.add_child(f"l1d-cache-{i}", l1d_cache)

            if hasattr(l1i_cache, "prefetcher"):
                if isinstance(l1i_cache.prefetcher, FetchDirectedPrefetcher):
                    fdp_prefetchers.append(l1i_cache.prefetcher)

            # Connect buses
            self.l2buses[i].mem_side_ports = l2_node.cache.cpu_side
            l2_node.cache.mem_side = self.l2_to_l3_bus.cpu_side_ports

            # L1 → L2
            l1i_node.cache.mem_side = self.l2buses[i].cpu_side_ports
            l1d_node.cache.mem_side = self.l2buses[i].cpu_side_ports

            # CPU ↔ L1
            cpu.connect_icache(l1i_node.cache.cpu_side)
            cpu.connect_dcache(l1d_node.cache.cpu_side)

            def _register_mmu_if_va(pf, mmu):
                if isinstance(pf, MultiPrefetcher):
                    for p in pf.prefetchers:
                        _register_mmu_if_va(p, mmu)
                else:
                    if getattr(pf, "use_virtual_addresses", False):
                        pf.registerMMU(mmu)
            
            def _for_each_pf(pf, fn):
                if isinstance(pf, MultiPrefetcher):
                    for p in pf.prefetchers:
                        _for_each_pf(p, fn)
                else:
                    fn(pf)
            
            def _hook_sip_to_l1d_fills(l2_pf, l1d_cache):
                def _maybe_hook(pf):
                    if isinstance(pf, IndirectMemoryPrefetcher):
                        pf.listenFromProbe(l1d_cache, "Fill")
                _for_each_pf(l2_pf, _maybe_hook)

            _register_mmu_if_va(l1d_node.cache.prefetcher, cpu.core.mmu)
            _register_mmu_if_va(l2_node.cache.prefetcher, cpu.core.mmu)
            _hook_sip_to_l1d_fills(l2_node.cache.prefetcher, l1d_node.cache)

            # L1I prefetcher hooks
            if self._enable_fdp_prefetcher and fdp_prefetchers:
                fdp_pf = fdp_prefetchers[i] if i < len(fdp_prefetchers) else None
                if fdp_pf:
                    fdp_pf.registerCache(l1i_cache)
                    fdp_pf.cpu = cpu.core
                    fdp_pf.registerMMU(cpu.core.mmu)

            self._connect_table_walker(i, cpu)

            if board.get_processor().get_isa() == ISA.X86:
                int_req_port = self.membus.mem_side_ports
                int_resp_port = self.membus.cpu_side_ports
                cpu.connect_interrupt(int_req_port, int_resp_port)
            else:
                cpu.connect_interrupt()

        if board.has_coherent_io():
            self._setup_io_cache(board)

    def _connect_table_walker(self, cpu_id: int, cpu: BaseCPU) -> None:
        cpu.connect_walker_ports(
            self.mmubus.cpu_side_ports,
            self.mmubus.cpu_side_ports,
        )

    def _setup_io_cache(self, board: AbstractBoard) -> None:
        self.iocache = Cache(
            assoc=8,
            tag_latency=50,
            data_latency=50,
            response_latency=50,
            mshrs=20,
            size="8KiB",
            tgts_per_mshr=12,
            addr_ranges=board.mem_ranges,
        )
        self.iocache.mem_side = self.membus.cpu_side_ports
        self.iocache.cpu_side = board.get_mem_side_coherent_io_port()
