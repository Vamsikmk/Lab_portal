import React, { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import {
  MagnifyingGlassIcon,
  FunnelIcon,
  DocumentArrowDownIcon,
  EyeIcon,
  PencilIcon,
  BeakerIcon,
} from '@heroicons/react/24/outline'

interface Sample {
  id: string
  customerName: string
  vendorName: string
  sampleType: string
  status: 'submitted' | 'processing' | 'completed' | 'failed'
  priority: 'high' | 'medium' | 'low'
  submittedAt: string
  completedAt?: string
  fastqFileUrl?: string
  reportUrl?: string
  notes?: string
}

const StatusBadge = ({ status }: { status: string }) => {
  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'submitted':
        return 'bg-blue-100 text-blue-800'
      case 'processing':
        return 'bg-yellow-100 text-yellow-800'
      case 'completed':
        return 'bg-green-100 text-green-800'
      case 'failed':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-secondary-100 text-secondary-800'
    }
  }

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(status)}`}>
      {status}
    </span>
  )
}

const PriorityBadge = ({ priority }: { priority: 'high' | 'medium' | 'low' }) => {
  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'bg-red-100 text-red-800'
      case 'medium':
        return 'bg-yellow-100 text-yellow-800'
      case 'low':
        return 'bg-green-100 text-green-800'
      default:
        return 'bg-secondary-100 text-secondary-800'
    }
  }

  return (
    <span className={`inline-flex items-center px-2 py-1 rounded text-xs font-medium ${getPriorityColor(priority)}`}>
      {priority.toUpperCase()}
    </span>
  )
}

export default function Samples() {
  const [samples, setSamples] = useState<Sample[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [priorityFilter, setPriorityFilter] = useState<string>('all')
  const [currentPage, setCurrentPage] = useState(1)
  const itemsPerPage = 10

  useEffect(() => {
    // Simulate API call - replace with actual API call
    const fetchSamples = async () => {
      try {
        // Mock data for demonstration
        setTimeout(() => {
          setSamples([
            {
              id: 'SMP-2024-001',
              customerName: 'BioTech Solutions',
              vendorName: 'GeneLab Inc.',
              sampleType: 'Gut Microbiome',
              status: 'processing',
              priority: 'high',
              submittedAt: '2024-01-15T10:30:00Z',
              notes: 'Rush order - clinical trial sample',
            },
            {
              id: 'SMP-2024-002',
              customerName: 'Health Analytics Co',
              vendorName: 'MicroSeq Labs',
              sampleType: 'Soil Microbiome',
              status: 'submitted',
              priority: 'medium',
              submittedAt: '2024-01-15T09:15:00Z',
            },
            {
              id: 'SMP-2024-003',
              customerName: 'Research Institute',
              vendorName: 'GeneLab Inc.',
              sampleType: 'Water Sample',
              status: 'completed',
              priority: 'low',
              submittedAt: '2024-01-15T08:45:00Z',
              completedAt: '2024-01-15T14:30:00Z',
              reportUrl: '/reports/SMP-2024-003.pdf',
            },
            {
              id: 'SMP-2024-004',
              customerName: 'MicroGen Labs',
              vendorName: 'BioSequence Corp',
              sampleType: 'Oral Microbiome',
              status: 'processing',
              priority: 'high',
              submittedAt: '2024-01-15T08:00:00Z',
              fastqFileUrl: '/files/SMP-2024-004.fastq',
            },
            {
              id: 'SMP-2024-005',
              customerName: 'Clinical Partners',
              vendorName: 'MicroSeq Labs',
              sampleType: 'Skin Microbiome',
              status: 'failed',
              priority: 'medium',
              submittedAt: '2024-01-14T16:30:00Z',
              notes: 'Processing failed - insufficient DNA quality',
            },
            // Add more mock samples...
            {
              id: 'SMP-2024-006',
              customerName: 'Academic Research',
              vendorName: 'GeneLab Inc.',
              sampleType: 'Environmental',
              status: 'completed',
              priority: 'low',
              submittedAt: '2024-01-14T15:20:00Z',
              completedAt: '2024-01-15T11:45:00Z',
              reportUrl: '/reports/SMP-2024-006.pdf',
            },
            {
              id: 'SMP-2024-007',
              customerName: 'Pharma Corp',
              vendorName: 'BioSequence Corp',
              sampleType: 'Gut Microbiome',
              status: 'submitted',
              priority: 'high',
              submittedAt: '2024-01-14T14:10:00Z',
            },
            {
              id: 'SMP-2024-008',
              customerName: 'Wellness Clinic',
              vendorName: 'MicroSeq Labs',
              sampleType: 'Oral Microbiome',
              status: 'processing',
              priority: 'medium',
              submittedAt: '2024-01-14T13:30:00Z',
            },
          ])
          setLoading(false)
        }, 1000)
      } catch (error) {
        console.error('Failed to fetch samples:', error)
        setLoading(false)
      }
    }

    fetchSamples()
  }, [])

  // Filter samples based on search and filters
  const filteredSamples = samples.filter(sample => {
    const matchesSearch = searchTerm === '' || 
      sample.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      sample.customerName.toLowerCase().includes(searchTerm.toLowerCase()) ||
      sample.sampleType.toLowerCase().includes(searchTerm.toLowerCase())
    
    const matchesStatus = statusFilter === 'all' || sample.status === statusFilter
    const matchesPriority = priorityFilter === 'all' || sample.priority === priorityFilter
    
    return matchesSearch && matchesStatus && matchesPriority
  })

  // Pagination
  const totalPages = Math.ceil(filteredSamples.length / itemsPerPage)
  const startIndex = (currentPage - 1) * itemsPerPage
  const endIndex = startIndex + itemsPerPage
  const currentSamples = filteredSamples.slice(startIndex, endIndex)

  const handleStatusChange = async (sampleId: string, newStatus: string) => {
    // In a real app, this would make an API call
    setSamples(prevSamples =>
      prevSamples.map(sample =>
        sample.id === sampleId
          ? { ...sample, status: newStatus as any }
          : sample
      )
    )
  }

  if (loading) {
    return (
      <Layout title="Sample Management">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        </div>
      </Layout>
    )
  }

  return (
    <Layout title="Sample Management">
      <div className="space-y-6">
        {/* Header Actions */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
          <div className="mb-4 sm:mb-0">
            <h2 className="text-2xl font-bold text-secondary-900">Sample Management</h2>
            <p className="mt-1 text-sm text-secondary-500">
              Track and manage all sample submissions and processing
            </p>
          </div>
          <div className="flex space-x-3">
            <button className="inline-flex items-center px-4 py-2 border border-secondary-300 rounded-md shadow-sm bg-white text-sm font-medium text-secondary-700 hover:bg-secondary-50">
              <DocumentArrowDownIcon className="h-4 w-4 mr-2" />
              Export
            </button>
            <button className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm bg-primary-600 text-sm font-medium text-white hover:bg-primary-700">
              <BeakerIcon className="h-4 w-4 mr-2" />
              New Sample
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-white p-4 rounded-lg shadow-sm border border-secondary-200">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
            {/* Search */}
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <MagnifyingGlassIcon className="h-5 w-5 text-secondary-400" />
              </div>
              <input
                type="text"
                placeholder="Search samples..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="block w-full pl-10 pr-3 py-2 border border-secondary-300 rounded-md leading-5 bg-white placeholder-secondary-500 focus:outline-none focus:placeholder-secondary-400 focus:ring-1 focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
              />
            </div>

            {/* Status Filter */}
            <div>
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="block w-full px-3 py-2 border border-secondary-300 bg-white rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
              >
                <option value="all">All Statuses</option>
                <option value="submitted">Submitted</option>
                <option value="processing">Processing</option>
                <option value="completed">Completed</option>
                <option value="failed">Failed</option>
              </select>
            </div>

            {/* Priority Filter */}
            <div>
              <select
                value={priorityFilter}
                onChange={(e) => setPriorityFilter(e.target.value)}
                className="block w-full px-3 py-2 border border-secondary-300 bg-white rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
              >
                <option value="all">All Priorities</option>
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select>
            </div>

            {/* Clear Filters */}
            <div>
              <button
                onClick={() => {
                  setSearchTerm('')
                  setStatusFilter('all')
                  setPriorityFilter('all')
                }}
                className="w-full px-3 py-2 text-sm text-secondary-600 border border-secondary-300 rounded-md hover:bg-secondary-50"
              >
                Clear Filters
              </button>
            </div>
          </div>
        </div>

        {/* Sample Table */}
        <div className="bg-white shadow-sm rounded-lg border border-secondary-200 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-secondary-200">
              <thead className="bg-secondary-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Sample ID
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Customer
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Vendor
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Type
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Priority
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Submitted
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-secondary-200">
                {currentSamples.map((sample) => (
                  <tr key={sample.id} className="hover:bg-secondary-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-primary-600">{sample.id}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-secondary-900">{sample.customerName}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-secondary-900">{sample.vendorName}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-secondary-900">{sample.sampleType}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <StatusBadge status={sample.status} />
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <PriorityBadge priority={sample.priority} />
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-secondary-500">
                      {new Date(sample.submittedAt).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <div className="flex space-x-2">
                        <button
                          className="text-primary-600 hover:text-primary-900"
                          title="View Details"
                        >
                          <EyeIcon className="h-4 w-4" />
                        </button>
                        <button
                          className="text-secondary-600 hover:text-secondary-900"
                          title="Edit Sample"
                        >
                          <PencilIcon className="h-4 w-4" />
                        </button>
                        {sample.reportUrl && (
                          <button
                            className="text-green-600 hover:text-green-900"
                            title="Download Report"
                          >
                            <DocumentArrowDownIcon className="h-4 w-4" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="px-6 py-3 border-t border-secondary-200 bg-secondary-50">
            <div className="flex items-center justify-between">
              <div className="flex items-center text-sm text-secondary-500">
                Showing {startIndex + 1} to {Math.min(endIndex, filteredSamples.length)} of {filteredSamples.length} samples
              </div>
              <div className="flex space-x-2">
                <button
                  onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
                  disabled={currentPage === 1}
                  className="px-3 py-1 text-sm border border-secondary-300 rounded-md bg-white hover:bg-secondary-50 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Previous
                </button>
                <span className="px-3 py-1 text-sm text-secondary-700">
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
                  disabled={currentPage === totalPages}
                  className="px-3 py-1 text-sm border border-secondary-300 rounded-md bg-white hover:bg-secondary-50 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Next
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}